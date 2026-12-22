"""Sitzungen, Anmeldeversuche und die zeitlich begrenzte Admin-Freigabe."""
import hashlib
import secrets
import time

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from . import config as cfg
from .credentials import matches, normalize
from .db import database

router = APIRouter(prefix="/api/session")


class Login(BaseModel):
    answer: str = Field(min_length=1, max_length=256)


class Unlock(BaseModel):
    password: str = Field(min_length=1, max_length=256)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def session_for(request):
    token = request.cookies.get(cfg.COOKIE)
    if not token or len(token) > 128:
        return None
    with database() as db:
        return db.execute("""SELECT * FROM sessions
                             WHERE token_hash=? AND auth_version=? AND expires>?""",
                          (digest(token), cfg.AUTH_VERSION, int(time.time()))).fetchone()


def describe(row):
    if row is None:
        return {"authenticated": False}
    return dict(authenticated=True, expires=row["expires"], adminUntil=row["admin_until"],
                canUnlock=bool(cfg.ADMIN), limits=cfg.LIMITS, demo=cfg.DEMO)


def check(request, purpose, text, hashes):
    address = request.client.host if request.client else "local"
    stamp = int(time.time())
    with database(write=True) as db:
        db.execute("DELETE FROM attempts WHERE at<=?", (stamp - 300,))
        count = db.execute("SELECT count(*) FROM attempts WHERE address=? AND purpose=?",
                           (address, purpose)).fetchone()[0]
        if count >= 8:
            raise HTTPException(429, "Zu viele Versuche. Bitte warte fünf Minuten.")
        db.execute("INSERT INTO attempts VALUES (?,?,?)", (address, purpose, stamp))
    if not matches(text, hashes):
        message = ("Das Admin-Passwort stimmt nicht." if purpose == "admin" else
                   "Das war noch nicht der richtige Name. Versuch es noch einmal.")
        raise HTTPException(403, message)
    with database(write=True) as db:
        db.execute("DELETE FROM attempts WHERE address=? AND purpose=?", (address, purpose))


def issue(request, response, *, admin=False):
    # Auch beim Rollenwechsel eine neue Sitzungskennung ausstellen.
    token = secrets.token_urlsafe(32)
    stamp = int(time.time())
    old = request.state.login
    expires = old["expires"] if admin else stamp + cfg.SESSION_SECONDS
    until = min(stamp + cfg.ADMIN_SECONDS, expires) if admin else 0
    with database(write=True) as db:
        db.execute("DELETE FROM sessions WHERE expires<=? OR auth_version<>?", (stamp, cfg.AUTH_VERSION))
        if old:
            removed = db.execute("DELETE FROM sessions WHERE token_hash=?", (old["token_hash"],))
            if admin and not removed.rowcount:
                raise HTTPException(401, "Bitte melde dich erneut an.")
        db.execute("INSERT INTO sessions VALUES (?,?,?,?)", (digest(token), cfg.AUTH_VERSION, expires, until))
    response.set_cookie(cfg.COOKIE, token, max_age=expires - stamp, httponly=True,
                        secure=cfg.SECURE, samesite="strict", path="/")
    return describe({"expires": expires, "admin_until": until})


@router.get("")
def status(request: Request):
    return describe(request.state.login)


@router.post("")
def login(payload: Login, request: Request, response: Response):
    check(request, "family", normalize(payload.answer), cfg.FAMILY)
    return issue(request, response)


@router.post("/admin")
def unlock(payload: Unlock, request: Request, response: Response):
    if not cfg.ADMIN:
        raise HTTPException(403, "Es wurde noch kein Admin-Passwort eingerichtet.")
    check(request, "admin", payload.password, cfg.ADMIN)
    return issue(request, response, admin=True)


@router.delete("/admin")
def lock(request: Request):
    token = request.state.login["token_hash"]
    with database(write=True) as db:
        db.execute("UPDATE sessions SET admin_until=0 WHERE token_hash=?", (token,))
    return describe(session_for(request))


@router.delete("")
def logout(request: Request, response: Response):
    if request.state.login:
        with database(write=True) as db:
            db.execute("DELETE FROM sessions WHERE token_hash=?", (request.state.login["token_hash"],))
    response.delete_cookie(cfg.COOKIE, path="/", secure=cfg.SECURE, httponly=True, samesite="strict")
    return {"authenticated": False}


def require_admin(db, request):
    # Innerhalb der Löschtransaktion neu prüfen, auch bei direktem API-Aufruf.
    stamp = int(time.time())
    if not db.execute("""SELECT 1 FROM sessions WHERE token_hash=? AND auth_version=?
                         AND expires>? AND admin_until>?""",
                      (request.state.login["token_hash"], cfg.AUTH_VERSION, stamp, stamp)).fetchone():
        raise HTTPException(403, "Nur ein freigeschalteter Admin kann Mitglieder, Alben und Dateien löschen.")
