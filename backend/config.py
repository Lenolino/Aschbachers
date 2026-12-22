"""Einstellungen beim Start aus Umgebung und lokalen Dateien einlesen."""
import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", interpolate=False)
load_dotenv(ROOT / "backend" / "defaults.env", interpolate=False)
DEMO = os.getenv("ASCHBACHER_MODE") == "demo"
DATA = ROOT / os.getenv("DATA_DIR", "data") / ("demo" if DEMO else "familie")
MEDIA = DATA / "medien"
DB = DATA / "familie.sqlite3"
DIST = ROOT / "frontend" / "dist"
FAMILY = os.environ["FAMILY_HASHES"].strip()
ADMIN = os.getenv("ADMIN_HASH", "").strip()
if not FAMILY:
    raise ValueError("Bitte mit start.py --zugang eine Antwort festlegen.")
for group in [FAMILY, ADMIN] if ADMIN else [FAMILY]:
    for pair in group.split(","):
        salt, digest = pair.split(":")
        if len(bytes.fromhex(salt)) != 16 or len(bytes.fromhex(digest)) != 32:
            raise ValueError("Anmeldewert ungültig. Bitte Zugang neu einrichten.")
AUTH_VERSION = hashlib.sha256((FAMILY + "|" + ADMIN).encode()).hexdigest()
COOKIE = "asch_demo" if DEMO else "asch_familie"
SECURE = os.getenv("COOKIE_SECURE", "false").lower() in ("1", "true", "yes")


def number(name, default, upper):
    n = int(os.getenv(name, str(default)))
    if not 1 <= n <= upper:
        raise ValueError(f"{name} muss zwischen 1 und {upper} liegen.")
    return n


def allowed(name, supported):
    values = {v.strip().lower().lstrip(".") for v in os.getenv(name, supported).split(",") if v.strip()}
    if not values.issubset(supported.split(",")):
        raise ValueError(f"{name} enthält nicht unterstützte Formate.")
    return sorted(values)


SESSION_SECONDS = number("SESSION_HOURS", 12, 720) * 3600
ADMIN_SECONDS = number("ADMIN_MINUTES", 15, 1440) * 60
IMAGES = allowed("IMAGE_TYPES", "jpg,jpeg,png,webp")
VIDEOS = allowed("VIDEO_TYPES", "mp4,mov,webm")
if not IMAGES:
    raise ValueError("Lasse mindestens ein Bildformat zu.")
PHOTO_MB = number("PHOTO_MB", 12, 100)
VIDEO_MB = number("VIDEO_MB", 150, 2048)
LIMITS = dict(images=IMAGES, videos=VIDEOS, photoMB=PHOTO_MB, videoMB=VIDEO_MB)
