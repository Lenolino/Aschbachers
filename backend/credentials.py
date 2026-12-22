"""Gemeinsam für Einrichtungsassistent und API. Braucht nur Python."""
import hashlib
import secrets


def normalize(answer: str) -> str:
    return answer.strip().casefold()


def encode(text: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", text.encode("utf-8"), bytes.fromhex(salt), 600_000)
    return salt + ":" + digest.hex()


def matches(text: str, choices: str) -> bool:
    ok = False
    for stored in choices.split(","):
        if stored:
            salt, _ = stored.split(":")
            ok |= secrets.compare_digest(encode(text, salt), stored)
    return ok
