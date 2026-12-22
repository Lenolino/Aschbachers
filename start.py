"""Startet die lokale Anwendung. Aufruf im Projektordner mit python3 start.py --demo."""
import argparse
import getpass
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "backend" / "requirements.txt"


def configure(admin):
    from backend.credentials import encode, normalize

    key = "ADMIN_HASH" if admin else "FAMILY_HASHES"
    if admin:
        value = getpass.getpass("Neues Admin-Passwort (mindestens 12 Zeichen): ")
        if len(value.strip()) < 12 or len(value) > 256 or value != getpass.getpass("Wiederholen: "):
            sys.exit("Passwörter zu kurz, zu lang oder unterschiedlich. Keine Änderung.")
        hashes = encode(value)
    else:
        first = normalize(getpass.getpass("Neue Antwort auf die Hundefrage: "))
        second = normalize(getpass.getpass("Zweite Schreibweise (optional, sonst Enter): "))
        if not first or max(len(first), len(second)) > 256:
            sys.exit("Die Antwort fehlt oder ist zu lang. Keine Änderung.")
        hashes = ",".join(encode(x) for x in dict.fromkeys([first, second]) if x)

    path = ROOT / ".env"
    lines = path.read_text("utf-8").splitlines() if path.exists() else []
    lines = [line for line in lines if line.split("=", 1)[0].strip() != key]
    temp = ROOT / ".env.new"
    temp.write_text("\n".join(lines + [key + "=" + hashes]) + "\n", encoding="utf-8")
    temp.chmod(0o600)
    temp.replace(path)
    print("In .env gespeichert. Starte den Server neu, damit die Änderung wirkt.")


def main():
    if sys.version_info < (3, 11):
        sys.exit("Bitte Python ab Version 3.11 installieren. Empfehlung 3.12 oder 3.13.")
    parser = argparse.ArgumentParser(description="Die Aschbachers lokal öffnen")
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--demo", action="store_true", help="Separates Archiv mit Beispielen")
    choices.add_argument("--admin", action="store_true", help="Admin-Passwort setzen und beenden")
    choices.add_argument("--zugang", action="store_true", help="Familienantworten ändern und beenden")
    parser.add_argument("--port", type=int, default=8000)
    opts = parser.parse_args()
    if opts.admin or opts.zugang:
        return configure(opts.admin)

    if not (ROOT / "frontend/dist/index.html").is_file():
        sys.exit("Die Oberfläche fehlt. Im Ordner frontend zuerst npm ci und npm run build ausführen.")
    if not 1024 <= opts.port <= 65535:
        sys.exit("Bitte einen Port von 1024 bis 65535 wählen.")
    if not PYTHON.is_file():
        print("Richte eine eigene Python-Umgebung ein …", flush=True)
        venv.create(ENV, with_pip=True)
    receipt = ENV / "installiert.txt"
    pins = REQUIREMENTS.read_text("utf-8")
    if not receipt.exists() or receipt.read_text("utf-8") != pins:
        print("Installiere die benötigten Pakete …", flush=True)
        subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", str(REQUIREMENTS)], check=True)
        receipt.write_text(pins, encoding="utf-8")
    os.chdir(ROOT)
    os.environ["ASCHBACHER_MODE"] = "demo" if opts.demo else "familie"
    print(f"Archiv {os.environ['ASCHBACHER_MODE']}  ·  http://127.0.0.1:{opts.port}  ·  Beenden mit Strg+C",
          flush=True)
    os.execv(str(PYTHON), [str(PYTHON), "-m", "uvicorn", "backend.app:app",
                           "--host", "127.0.0.1", "--port", str(opts.port), "--no-access-log"])


if __name__ == "__main__":
    main()
