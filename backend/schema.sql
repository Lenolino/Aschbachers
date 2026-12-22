PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 120),
    birthdate TEXT NOT NULL,
    photo TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS relations (
    parent_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    child_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    PRIMARY KEY (parent_id, child_id),
    CHECK (parent_id <> child_id)
);
CREATE INDEX IF NOT EXISTS by_child ON relations(child_id);

CREATE TABLE IF NOT EXISTS albums (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 100),
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS media (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    album_id INTEGER NOT NULL REFERENCES albums(id) ON DELETE CASCADE,
    path TEXT NOT NULL UNIQUE,
    preview TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('image','video')),
    original_name TEXT NOT NULL,
    uploaded_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS album_media ON media(album_id, id);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    auth_version TEXT NOT NULL,
    expires INTEGER NOT NULL,
    admin_until INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS attempts (address TEXT NOT NULL, purpose TEXT NOT NULL, at INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS attempt_lookup ON attempts(address,purpose,at);
CREATE TABLE IF NOT EXISTS markers (name TEXT PRIMARY KEY);
PRAGMA user_version = 1;
