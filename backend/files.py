"""Dateien bleiben außerhalb des öffentlichen Frontends. Nur interne Namen werden verwendet."""
import shutil
from pathlib import Path
from uuid import uuid4

import av
from fastapi import HTTPException
from fastapi.responses import FileResponse
from PIL import Image, ImageOps

from . import config as cfg

IMAGE_FORMAT = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
        ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}


def internal_file(name):
    if not name or Path(name).name != name or not (cfg.MEDIA / name).is_file():
        raise HTTPException(404, "Diese Datei ist nicht verfügbar.")
    return FileResponse(cfg.MEDIA / name, media_type=MIME[Path(name).suffix])


def remove(*paths):
    for name in paths:
        if name:
            (cfg.MEDIA / name).unlink(missing_ok=True)


def as_jpeg(image, name, side):
    img = ImageOps.exif_transpose(image)
    img.thumbnail((side, side), Image.Resampling.LANCZOS)
    if img.has_transparency_data:
        rgba = img.convert("RGBA")
        img = Image.new("RGB", rgba.size, "#fffaf0")
        img.paste(rgba, mask=rgba.getchannel("A"))
    img.convert("RGB").save(cfg.MEDIA / name, "JPEG", quality=89, optimize=True)


def process_image(stream, ext, name, preview, avatar):
    with Image.open(stream, formats=[IMAGE_FORMAT[ext]]) as image:
        if image.width * image.height > 50_000_000:
            raise HTTPException(413, "Das Foto hat mehr als 50 Megapixel. Bitte verkleinere es.")
        image.load()
        as_jpeg(image, preview, 480 if avatar else 840)
        if avatar:
            as_jpeg(image, name, 1800)


def process_video(stream, ext, preview):
    # Eingabeformat festlegen, externe Quellen beim Lesen des Containers sperren.
    header = stream.read(256)
    stream.seek(0)
    if ext == "webm":
        valid = header.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in header
        fmt = "matroska"
    else:
        valid = header[4:8] == b"ftyp" and ((header[8:12] == b"qt  ") == (ext == "mov"))
        fmt = "mov"
    if not valid:
        raise ValueError("Format passt nicht zur Endung")
    with av.open(stream, mode="r", format=fmt, options={"protocol_whitelist": "pipe"}) as movie:
        track = next(iter(movie.streams.video))
        if not 0 < track.width * track.height <= 36_000_000:
            raise HTTPException(413, "Dieses Video hat eine zu hohe Auflösung.")
        frame = next(movie.decode(video=0))
        still = frame.to_image()
        if frame.rotation:
            still = still.rotate(frame.rotation, expand=True)
        as_jpeg(still, preview, 840)


def store(upload, *, avatar=False):
    original = Path((upload.filename or "").replace("\\", "/")).name
    ext = Path(original).suffix.lower().lstrip(".")
    if ext in cfg.IMAGES:
        kind, limit = "image", cfg.PHOTO_MB
    elif not avatar and ext in cfg.VIDEOS:
        kind, limit = "video", cfg.VIDEO_MB
    else:
        raise HTTPException(415, "Dieses Dateiformat ist hier nicht erlaubt.")
    if not upload.size or upload.size > limit * 1024 * 1024:
        raise HTTPException(413, f"Die Datei ist leer oder größer als {limit} MB.")
    key = uuid4().hex
    name = key + (".jpg" if avatar else "." + ext)
    preview = key + "-klein.jpg"
    stream = upload.file
    try:
        if not avatar:
            with (cfg.MEDIA / name).open("xb") as destination:
                shutil.copyfileobj(stream, destination, 1024 * 1024)
            stream.seek(0)
        if kind == "image":
            process_image(stream, ext, name, preview, avatar)
        else:
            process_video(stream, ext, preview)
    except HTTPException:
        remove(name, preview)
        raise
    except Exception as exc:
        remove(name, preview)
        raise HTTPException(422, "Die Datei konnte nicht gelesen werden. Prüfe Format und Inhalt.") from exc
    return dict(path=name, preview=preview, kind=kind, original_name=original[:255])


def small_portrait(name):
    if not name or name.startswith("portrait-"):
        return name
    return Path(name).stem + "-klein.jpg"
