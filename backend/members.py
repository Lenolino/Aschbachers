"""Profile und Beziehungen. Beide Richtungen stammen aus derselben Tabelle."""
from datetime import date
import re

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field, PositiveInt, ValidationError

from . import files
from .auth import require_admin
from .db import database, now

router = APIRouter(prefix="/api/members")


class Profile(BaseModel):
    name: str
    birthdate: str
    parents: list[PositiveInt] = Field(max_length=200)
    children: list[PositiveInt] = Field(max_length=1000)
    updated_at: str | None = None


def read_profile(data):
    try:
        record = Profile.model_validate_json(data, strict=True)
    except ValidationError:
        raise HTTPException(422, "Prüfe bitte Name, Geburtsdatum und Verwandtschaft.")
    record.name = " ".join(record.name.split())
    if not 1 <= len(record.name) <= 120:
        raise HTTPException(422, "Bitte gib einen Namen mit höchstens 120 Zeichen ein.")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", record.birthdate):
            raise ValueError
        if date.fromisoformat(record.birthdate) > date.today():
            raise ValueError
    except ValueError:
        raise HTTPException(422, "Bitte gib ein gültiges Geburtsdatum bis einschließlich heute ein.")
    return record


def find(db, ident):
    row = db.execute("SELECT * FROM members WHERE id=?", (ident,)).fetchone()
    if not row:
        raise HTTPException(404, "Dieses Familienmitglied ist nicht mehr vorhanden.")
    return row


def serialize(row):
    result = dict(row)
    result["has_photo"] = bool(result.pop("photo"))
    result.update(parents=[], children=[])
    return result


def one(db, ident):
    item = serialize(find(db, ident))
    for parent, child in db.execute("SELECT * FROM relations WHERE parent_id=? OR child_id=?", (ident, ident)):
        if parent == ident:
            item["children"].append(child)
        else:
            item["parents"].append(parent)
    return item


@router.get("")
def all_members():
    with database() as db:
        people = {r["id"]: serialize(r) for r in db.execute("SELECT * FROM members ORDER BY birthdate, id")}
        for parent, child in db.execute("SELECT * FROM relations"):
            people[parent]["children"].append(child)
            people[child]["parents"].append(parent)
        return list(people.values())


@router.get("/{ident}")
def member(ident: int):
    with database() as db:
        return one(db, ident)


@router.get("/{ident}/photo")
def photo(ident: int, small: bool = False):
    with database() as db:
        name = find(db, ident)["photo"]
    return files.internal_file(files.small_portrait(name) if small else name)


def disconnect(db, ident):
    db.execute("DELETE FROM relations WHERE parent_id=? OR child_id=?", (ident, ident))


def touch(db, relatives, stamp):
    db.executemany("UPDATE members SET updated_at=? WHERE id=?", [(stamp, i) for i in relatives])


def link(db, ident, record, previous, stamp):
    parents, children = set(record.parents), set(record.children)
    relatives = parents | children
    if ident in relatives or parents & children:
        raise HTTPException(422, "Eine Person kann nicht gleichzeitig Elternteil und Kind sein.")
    known = {row[0] for row in db.execute("SELECT id FROM members")}
    if not relatives <= known:
        raise HTTPException(409, "Ein ausgewähltes Mitglied fehlt. Bitte lade die Seite neu.")
    disconnect(db, ident)
    db.executemany("INSERT INTO relations VALUES (?,?)",
                   [(p, ident) for p in parents] + [(ident, c) for c in children])
    # UNION vermeidet Endlosschleifen. Nur ein Kreis über die bearbeitete Person kann neu sein.
    cycle = db.execute("""WITH RECURSIVE below(id) AS (
                          SELECT child_id FROM relations WHERE parent_id=?
                          UNION SELECT r.child_id FROM relations r JOIN below b ON r.parent_id=b.id
                          ) SELECT 1 FROM below WHERE id=?""", (ident, ident)).fetchone()
    if cycle:
        raise HTTPException(422, "Diese Verbindung würde eine Person zum eigenen Vorfahren machen.")
    changed = (parents ^ set(previous["parents"])) | (children ^ set(previous["children"]))
    touch(db, changed, stamp)


def save(data, photo, ident=None):
    record = read_profile(data)
    saved = files.store(photo, avatar=True) if photo else None
    old = None
    try:
        with database(write=True) as db:
            stamp = now()
            if ident is None:
                previous = {"parents": [], "children": []}
                ident = db.execute("""INSERT INTO members(name,birthdate,photo,created_at,updated_at)
                                      VALUES (?,?,?,?,?)""", (record.name, record.birthdate,
                                      saved["path"] if saved else None, stamp, stamp)).lastrowid
            else:
                previous = one(db, ident)
                if record.updated_at != previous["updated_at"]:
                    raise HTTPException(409, "Dieses Profil wurde inzwischen geändert. Bitte lade es neu.")
                old = find(db, ident)["photo"]
                db.execute("UPDATE members SET name=?,birthdate=?,photo=?,updated_at=? WHERE id=?",
                           (record.name, record.birthdate, saved["path"] if saved else old, stamp, ident))
            link(db, ident, record, previous, stamp)
            result = one(db, ident)
    except Exception:
        if saved:
            files.remove(saved["path"], saved["preview"])
        raise
    if saved and old:
        files.remove(old, files.small_portrait(old))
    return result


@router.post("", status_code=201)
def create(data: str = Form(...), photo: UploadFile | None = File(None)):
    return save(data, photo)


@router.put("/{ident}")
def update(ident: int, data: str = Form(...), photo: UploadFile | None = File(None)):
    return save(data, photo, ident)


@router.delete("/{ident}", status_code=204)
def delete(ident: int, request: Request):
    with database(write=True) as db:
        require_admin(db, request)
        row = find(db, ident)
        previous = one(db, ident)
        touch(db, previous["parents"] + previous["children"], now())
        db.execute("DELETE FROM members WHERE id=?", (ident,))
    files.remove(row["photo"], files.small_portrait(row["photo"]))
