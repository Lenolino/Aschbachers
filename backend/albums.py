"""Alben und geschützte Medien. Pro Anfrage wird genau eine Datei angenommen."""
from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from pydantic import BaseModel

from .auth import require_admin
from . import files
from .db import database, now

router = APIRouter(prefix="/api")
PUBLIC_FIELDS = "id, album_id, kind, original_name, uploaded_at"


class Album(BaseModel):
    title: str
    description: str = ""


def find(db, ident):
    album = db.execute("SELECT * FROM albums WHERE id=?", (ident,)).fetchone()
    if not album:
        raise HTTPException(404, "Dieses Album gibt es nicht.")
    return dict(album)


@router.get("/albums")
def albums():
    with database() as db:
        return [dict(row) for row in db.execute("""
            SELECT a.*, count(m.id) AS count, min(m.id) AS cover
            FROM albums a LEFT JOIN media m ON a.id=m.album_id
            GROUP BY a.id ORDER BY a.id DESC""")]


@router.post("/albums", status_code=201)
def create(payload: Album):
    title, text = payload.title.strip(), payload.description.strip()
    if not 1 <= len(title) <= 100 or len(text) > 1000:
        raise HTTPException(422, "Bitte gib einen Titel (bis 100 Zeichen) und höchstens 1.000 Zeichen Text ein.")
    with database(write=True) as db:
        ident = db.execute("INSERT INTO albums(title,description,created_at) VALUES (?,?,?)",
                           (title, text, now())).lastrowid
        return find(db, ident)


@router.get("/albums/{ident}")
def read(ident: int):
    with database() as db:
        album = find(db, ident)
        album["media"] = [dict(row) for row in db.execute(
            f"SELECT {PUBLIC_FIELDS} FROM media WHERE album_id=? ORDER BY id", (ident,))]
        return album


@router.delete("/albums/{ident}", status_code=204)
def delete_album(ident: int, request: Request):
    with database(write=True) as db:
        require_admin(db, request)
        find(db, ident)
        media = db.execute("SELECT path, preview FROM media WHERE album_id=?", (ident,)).fetchall()
        db.execute("DELETE FROM albums WHERE id=?", (ident,))
    for item in media:
        files.remove(item["path"], item["preview"])


@router.post("/albums/{ident}/media", status_code=201)
def add(ident: int, file: UploadFile = File(...)):
    with database() as db:
        find(db, ident)
    saved = files.store(file)
    try:
        with database(write=True) as db:
            cursor = db.execute("""INSERT INTO media(album_id,path,preview,kind,original_name,uploaded_at)
                                   VALUES (:album,:path,:preview,:kind,:original_name,:stamp)""",
                                {**saved, "album": ident, "stamp": now()})
            return dict(db.execute(f"SELECT {PUBLIC_FIELDS} FROM media WHERE id=?",
                                   (cursor.lastrowid,)).fetchone())
    except Exception:
        files.remove(saved["path"], saved["preview"])
        raise


@router.delete("/media/{ident}", status_code=204)
def delete_media(ident: int, request: Request):
    with database(write=True) as db:
        require_admin(db, request)
        row = db.execute("SELECT path, preview FROM media WHERE id=?", (ident,)).fetchone()
        if not row:
            raise HTTPException(404, "Diese Datei gibt es nicht.")
        db.execute("DELETE FROM media WHERE id=?", (ident,))
    files.remove(row["path"], row["preview"])


@router.get("/media/{ident}")
def media(ident: int, small: bool = False):
    with database() as db:
        row = db.execute("SELECT path, preview FROM media WHERE id=?", (ident,)).fetchone()
        if not row:
            raise HTTPException(404, "Dieses Bild oder Video ist nicht verfügbar.")
        return files.internal_file(row["preview" if small else "path"])
