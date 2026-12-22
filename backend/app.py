"""Gemeinsamer Einstieg für die API und die bereits gebaute Vue-Oberfläche."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from . import albums, auth, config as cfg, members
from .db import initialize


@asynccontextmanager
async def lifespan(app):
    initialize()
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


def error(status, message):
    return JSONResponse({"detail": message}, status_code=status, headers={"Cache-Control": "no-store"})


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return error(422, "Die Angaben sind unvollständig oder ungültig. Bitte prüfe die Felder.")


@app.middleware("http")
async def guard(request: Request, call_next):
    path = request.url.path
    private = path.startswith("/api/")
    try:
        if private:
            # Keine CORS-Freigabe. Fremde Seiten können den Pflichtheader nicht mitsenden.
            if request.method not in ("GET", "HEAD"):
                if (request.headers.get("x-aschbachers") != "1"
                        or request.headers.get("sec-fetch-site") == "cross-site"):
                    return error(403, "Bitte verwende zum Speichern die Familienseite.")
            request.state.login = await run_in_threadpool(auth.session_for, request)
            if path != "/api/session" and not request.state.login:
                return error(401, "Deine Sitzung ist abgelaufen. Bitte melde dich erneut an.")
            if request.method in ("POST", "PUT", "PATCH"):
                length = request.headers.get("content-length", "")
                if not length.isdecimal() or len(length) > 12:
                    return error(411, "Bitte sende die Datei mit bekannter Größe.")
                cap = 64 * 1024
                if path.startswith("/api/members"):
                    cap += cfg.PHOTO_MB * 1024**2
                if path.startswith("/api/albums/") and path.endswith("/media"):
                    cap += max(cfg.PHOTO_MB, cfg.VIDEO_MB) * 1024**2
                if int(length) > cap:
                    return error(413, "Dieser Upload ist zu groß. Bitte wähle eine kleinere Datei.")
        response = await call_next(request)
    except Exception:
        logging.exception("Anfrage konnte nicht abgeschlossen werden")
        return error(500, "Speichern oder Laden fehlgeschlagen. Bitte versuche es später erneut.")
    if private:
        response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' blob:; media-src 'self' blob:; "
        "style-src 'self' 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; "
        "object-src 'none'; form-action 'self'"
    )
    return response


app.include_router(auth.router)
app.include_router(members.router)
app.include_router(albums.router)
app.mount("/", StaticFiles(directory=cfg.DIST, html=True), name="website")
