"""SQLite-Verbindungen pro Vorgang. Beim Fehler rollt SQLite die Änderungen zurück."""
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import config as cfg

HERE = Path(__file__).parent


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


@contextmanager
def database(write=False):
    db = sqlite3.connect(cfg.DB, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db
    finally:
        db.close()


def initialize():
    cfg.MEDIA.mkdir(exist_ok=True, parents=True)
    with database() as db:
        db.executescript((HERE / "schema.sql").read_text("utf-8"))
    if cfg.DEMO:
        with database(write=True) as db:
            if not db.execute("SELECT 1 FROM markers WHERE name='demo'").fetchone():
                seed(db)
                db.execute("INSERT INTO markers VALUES ('demo')")


def seed(db):
    """Frei erfundene Personen und generierte Fotos, nur beim ersten Demo-Start."""
    people = [
        ("Rosa Aschbacher", "1946-05-20"), ("Franz Aschbacher", "1944-02-09"),
        ("Eva Hofer", "1975-06-17"), ("Paul Hofer", "1973-01-23"),
        ("Martin Aschbacher", "1979-03-13"), ("Klara Aschbacher", "1981-09-25"),
        ("Luisa Hofer", "2002-04-03"), ("Jakob Hofer", "2005-07-14"),
        ("Mia Aschbacher", "2008-05-30"), ("Felix Aschbacher", "2012-11-03"),
    ]
    stamp = now()
    for ident, (name, birth) in enumerate(people, 1):
        photo = f"portrait-{ident}.jpg" if ident < 10 else None
        if photo:
            shutil.copyfile(HERE / "demo" / photo, cfg.MEDIA / photo)
        db.execute("INSERT INTO members VALUES (?,?,?,?,?,?)", (ident, name, birth, photo, stamp, stamp))
    for parents, children in [([1, 2], [3, 5]), ([3, 4], [7, 8]), ([5, 6], [9, 10])]:
        db.executemany("INSERT INTO relations VALUES (?,?)", [(p, c) for p in parents for c in children])
    for aid, title, desc, photos in [
        (1, "Auf der Alm", "Ein Wochenende zwischen Obstwiesen und Bergsee.", [1, 3]),
        (2, "Omas Geburtstag", "Marillenkuchen und ein langer Nachmittag im Garten.", [2]),
        (3, "Unser Vierbeiner", "Die Lieblingswiese hinter dem Haus.", [4]),
    ]:
        db.execute("INSERT INTO albums VALUES (?,?,?,?)", (aid, title, desc, stamp))
        for n in photos:
            photo = f"album-{n}.jpg"
            shutil.copyfile(HERE / "demo" / photo, cfg.MEDIA / photo)
            db.execute("""INSERT INTO media(album_id,path,preview,kind,original_name,uploaded_at)
                          VALUES (?,?,?,'image',?,?)""", (aid, photo, photo, title + ".jpg", stamp))
    shutil.copyfile(HERE / "demo" / "sommer.mp4", cfg.MEDIA / "sommer.mp4")
    db.execute("""INSERT INTO media(album_id,path,preview,kind,original_name,uploaded_at)
                  VALUES (1,'sommer.mp4','album-1.jpg','video','Sommer auf der Alm.mp4',?)""", (stamp,))
