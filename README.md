# Die Aschbachers

Privates Familienarchiv mit einem interaktiven Stammbaum, bearbeitbaren Profilen und Fotoalben.
Die Oberfläche ist auf Deutsch. Das mitgelieferte Handbuch erklärt die Dateien und Abläufe Schritt für Schritt.

## Aufbau

Vue 3 zeichnet im Browser die Seiten. FastAPI nimmt Anfragen in Python an, prüft Rechte und Eingaben und liefert die fertige Vue-Anwendung aus. FastAPI bündelt dabei Formulare, Dateien und klar definierte Datenfelder. Uvicorn nimmt die HTTP-Verbindungen an. SQLite speichert strukturierte Daten in einer lokalen Datei. Das ist für den einzelnen Rechner praktisch, weil kein eigener Datenbankdienst eingerichtet werden muss. Fotos und Videos liegen außerhalb des öffentlich ausgelieferten Ordners.

| Ort | Inhalt |
| --- | --- |
| `start.py` | Lokaler Start, Installation, Einrichtung der beiden Zugänge |
| `requirements.txt` | Python-Abhängigkeiten für lokale Installation und Railpack |
| `backend/app.py` | FastAPI, Zugriffskontrolle vor dem Einlesen der Uploads, Auslieferung von `dist` |
| `backend/config.py`, `backend/defaults.env` | Einstellungen und vorbereitete Prüfwerte der Familienantworten |
| `backend/auth.py`, `backend/credentials.py` | Sitzungen, Admin-Freigabe, Anmeldeversuche und Passwortprüfung |
| `backend/db.py`, `backend/schema.sql` | SQLite, Tabellen und einmalige Demo-Einträge |
| `backend/members.py` | Mitglieder und gerichtete Beziehungen von Eltern zu Kindern |
| `backend/albums.py`, `backend/files.py` | Alben, Dateiprüfung, Vorschaubilder und geschützte Auslieferung |
| `backend/demo/` | Erfundene Personenbilder, vier Beispielbilder und eine kurze Diashow |
| `frontend/src/` | Vue-Seiten, Komponenten, Navigation, API-Aufrufe, Anordnung des Baums und CSS |
| `frontend/public/` | Öffentliche Illustration, Schriftarten und Bildmarke |
| `frontend/dist/` | Bereits gebaute, sofort nutzbare Version der Oberfläche |
| `frontend/package.json`, `package-lock.json`, `vite.config.js` | Werkzeuge, Versionen und Verbindung zum Backend während der Entwicklung |
| `docs/` | Bebildertes Handbuch und `openapi.json` mit den API-Pfaden und Anfragefeldern für Entwicklungswerkzeuge |
| `data/` | Beim Start erzeugte Daten, je nach Modus unter `demo/` oder `familie/` |
| `licenses/` | Lizenztexte der mitgelieferten Schriften, Symbole und Bibliotheken |

## Der erste Start

1. Archiv vollständig in einen beschreibbaren Ordner entpacken. Auf dem Mac im Terminal `cd ` mit einem Leerzeichen tippen, den entpackten Ordner hineinziehen und Enter drücken. Unter Windows im Ordner mit `start.py` ein Terminal öffnen.
2. Python 3.12 oder 3.13 mit pip und venv verwenden. Für die Erstinstallation der Python-Pakete sind eine Internetverbindung und Schreibrechte erforderlich. Der Starter legt eine eigene Umgebung unter `.venv` an. Der normale Start braucht weder Node.js noch npm.
3. Im Projektordner einen der folgenden Befehle ausführen und das Fenster offen lassen.

| Ziel | macOS / Linux | Windows |
| --- | --- | --- |
| Beispiele ausprobieren | `python3 start.py --demo` | `py start.py --demo` |
| Eigenes Archiv öffnen | `python3 start.py` | `py start.py` |
| Admin-Passwort setzen | `python3 start.py --admin` | `py start.py --admin` |
| Familienantworten ändern | `python3 start.py --zugang` | `py start.py --zugang` |

4. Sobald Uvicorn läuft, [http://127.0.0.1:8000](http://127.0.0.1:8000) im Browser öffnen. Der Einstieg führt zur Hundefrage. Beide vereinbarten Schreibweisen funktionieren, auch kleingeschrieben und mit Leerzeichen außen. Der Server ist nur auf diesem Rechner erreichbar.
5. Mit **Strg+C** im Terminal beenden, auch auf dem Mac. Ein neuer Start im gleichen Modus öffnet denselben Datenbestand. Falls Port 8000 belegt ist, z. B. `python3 start.py --demo --port 8010` verwenden und Port 8010 öffnen.

Die Demo und das eigene Archiv benutzen getrennte Datenbanken, Medienordner und Sitzungen. Die Zugangsregeln aus der Konfiguration sind gemeinsam. Die Demo wird nur einmal befüllt. Für einen Neustart mit unveränderten Beispielen zuerst den Server stoppen und den Ordner `data/demo` umbenennen. Ein Start ohne `--demo` beginnt beim ersten Mal leer.

## Bedienung und Rechte

- Im Stammbaum einen Namen suchen, eine Person anklicken oder zur Liste wechseln. Per Maus oder Finger lässt sich der Baum verschieben. Minus, Plus und die Einpassen-Schaltfläche steuern die Größe.
- Beim Eintragen sind vollständiger Name und Geburtsdatum Pflicht. Profilbild und Verknüpfungen sind optional. Zum Ergänzen eines Verwandten auf dem Profil „Kind ergänzen“ oder „Elternteil ergänzen“ wählen. Bereits vorhandene Personen über „Informationen bearbeiten“ verknüpfen. Das × an einer Zuordnung entfernt nur diese Verbindung.
- Ein Album bekommt einen Titel und optional eine Beschreibung. Das erste Medium dient als Titelbild. Dateien können einzeln, gemeinsam oder per Drag-and-drop hinzugefügt werden. Klick öffnet die Großansicht. Blättern mit Pfeiltasten, Schließen mit Esc. Das Original lässt sich in der Galerie herunterladen.
- Alle angemeldeten Familienmitglieder dürfen diese Aktionen ausführen. Eine eigene Benutzerregistrierung gibt es nicht.
- Für Löschrechte den Server anhalten und den Befehl mit `--admin` aufrufen. Ein eigenes Passwort mit mindestens 12 Zeichen zweimal eingeben. Das Terminal zeigt beim Tippen keine Zeichen. Anschließend den Server wieder im gewünschten Modus starten. Im Kopfbereich das Schild wählen und freischalten. Admins können Profile, einzelne Albumdateien und ganze Alben löschen. Beim Löschen eines Albums werden alle enthaltenen Fotos und Videos mit entfernt. Löschungen sind endgültig.
- Über das Schild kann die Admin-Freigabe vorzeitig beendet werden. Das Symbol ganz rechts meldet die Sitzung ab. Bei Änderungen an den Zugangswerten verlieren bisherige Sitzungen nach dem Neustart ihre Gültigkeit.

## Konfiguration

Die optionale Datei `.env` gehört neben `start.py`. Die Assistenten erzeugen sie bei Bedarf. Gewünschte Einstellungen aus `.env.example` ergänzen, eine schon eingerichtete Datei dabei beibehalten. Priorität von oben nach unten gilt für die echte Prozessumgebung, die lokale `.env` und die Vorgaben des Projekts. Änderungen erfordern einen Neustart.

| Variable | Vorgabe | Bedeutung |
| --- | --- | --- |
| `FAMILY_HASHES` | zwei Prüfwerte in `backend/defaults.env` | Mit `--zugang` eine oder zwei Schreibweisen setzen |
| `ADMIN_HASH` | leer | Ohne Einrichtung bleibt Löschen gesperrt |
| `PHOTO_MB` / `VIDEO_MB` | 12 / 150 | Pro Datei, intern 1 MB = 1.048.576 Byte |
| `IMAGE_TYPES` | `jpg,jpeg,png,webp` | Kommagetrennte Auswahl aus diesen Bildformaten, mindestens eines |
| `VIDEO_TYPES` | `mp4,mov,webm` | Kommagetrennte Auswahl, leer deaktiviert neue Videos |
| `SESSION_HOURS` / `ADMIN_MINUTES` | 12 / 15 | Feste Laufzeiten, Admin endet spätestens mit der Sitzung |
| `DATA_DIR` | `data` | Speicherbasis relativ zum Projekt oder als absoluter Pfad |
| `COOKIE_SECURE` | `false` | Bei einer HTTPS-Installation auf `true` setzen |

Die Prüfwerte sind mit PBKDF2-HMAC-SHA256 und individuellem Salt erstellt. Das Admin-Passwort ist exakt einzugeben. Der Familienzugang vergleicht mit `strip().casefold()`. Nach acht Anmeldeversuchen je Adresse und Zugangsart innerhalb von fünf Minuten wird der nächste Versuch vorläufig geblockt. Eine erfolgreiche Anmeldung löscht den entsprechenden Zähler.

## Oberfläche ändern

Das fertige Frontend liegt bereits in `frontend/dist`. Um die Vue-Dateien zu bearbeiten, zusätzlich Node.js (z. B. 22.12+ innerhalb der 22er-Reihe oder 24) mit npm installieren. Für den normalen Start wird dieser Abschnitt nicht benötigt.

Terminal 1 im Projektordner öffnen und `python3 start.py --demo` auf Port 8000 laufen lassen. Unter Windows jeweils `py` statt `python3` verwenden. Im zweiten Terminal ebenfalls im Projektordner starten.

```sh
cd frontend
npm ci
npm run dev
```

[http://127.0.0.1:5173](http://127.0.0.1:5173) zeigt die Arbeitsversion. Vite leitet `/api` an Port 8000 weiter. Änderungen in `src` erscheinen hier automatisch. `npm ci` installiert die durch die Sperrdatei festgelegten Pakete bei der ersten Einrichtung und nach Änderungen der Abhängigkeiten.

Den Vite-Prozess mit Strg+C anhalten und im selben Ordner `npm run build` ausführen. Das schreibt `dist` neu. Anschließend den Browser auf Port 8000 neu laden. Direkte Änderungen in `dist` werden beim Bauen überschrieben. Nach Python-Änderungen den Server neu starten.

Für eine manuelle Python-Einrichtung ist auch dieser Weg im Projektordner möglich. Standard ist das eigene Archiv. Unter Windows den Pfad `.venv\Scripts\python.exe` verwenden.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

## Bereitstellung auf Railway

Railway erkennt die Python-Abhängigkeiten in `requirements.txt`. `railway.json` startet FastAPI mit Uvicorns `backend.app:app` auf dem von Railway vorgegebenen Port. Für dauerhafte Daten ein Railway-Volume unter `/app/data` einhängen; dort liegen standardmäßig SQLite-Datenbank und Medien. In Railway `COOKIE_SECURE=true` setzen und vor der Veröffentlichung eigene Familienzugänge einrichten.

## REST-API

Alle Pfade beginnen mit `/api`. Der Browser sendet das HttpOnly-Cookie der Sitzung. Schreibende Anfragen tragen den Header `X-Aschbachers: 1`. Für POST und PUT wird eine bekannte Inhaltslänge benötigt. Die Oberfläche setzt alles Nötige. Es gibt keine allgemeine CORS-Freigabe. Der Platzhalter `{id}` aus der Tabelle heißt in `docs/openapi.json` und im Python-Code `ident`.

| Methode und Pfad | Eingabe oder Antwort |
| --- | --- |
| GET /session | Anmeldestatus, bei Anmeldung zusätzlich Ablaufzeiten, Modus und Upload-Grenzen |
| POST /session | JSON mit `answer`, setzt bei Erfolg eine Sitzung |
| DELETE /session | Sitzung und Cookie entfernen |
| POST /session/admin | JSON mit `password`, wechselt bei Erfolg die Sitzungskennung |
| DELETE /session/admin | Admin-Freigabe beenden |
| GET /members | Alle Profile inklusive Eltern- und Kinder-IDs |
| GET /members/{id} | Einzelnes Profil |
| POST /members | Formulardaten mit `data` und optional `photo` |
| PUT /members/{id} | Vollständiger Datensatz, zusätzlich unverändertes `updated_at` der gelesenen Version |
| DELETE /members/{id} | Nur mit aktueller Admin-Freigabe, Erfolg 204 |
| GET /members/{id}/photo | Profilbild, mit `?small=true` als Vorschau |
| GET /albums | Alben, Anzahl der Medien und ID des Titelbildes |
| POST /albums | JSON mit `title` und optional `description` |
| GET /albums/{id} | Album mit Medienliste |
| POST /albums/{id}/media | Multipart-Feld `file` für jeweils eine Datei |
| GET /media/{id} | Original oder mit `?small=true` das Vorschaubild |

Das Formularfeld `data` ist eine JSON-Zeichenkette, z. B. `{"name":"Anna Hofer","birthdate":"1998-04-09","parents":[],"children":[]}`. Eltern und Kinder werden über Zahlen-IDs verknüpft. Eine Beziehung wird nur einmal gespeichert. Selbstbezüge und Abstammungskreise werden abgelehnt. Alle beteiligten Verbindungen werden innerhalb einer Transaktion geändert. Der Versionsvergleich verhindert versehentliches Überschreiben inzwischen geänderter Profile. Gleichnamige Personen sind möglich. Für die Plausibilität der Geburtsabstände ist die Familie verantwortlich.

Vor dem Upload gelten Größen- und Endungsprüfungen. Der Server liest Bilder mit Pillow, akzeptiert maximal 50 Megapixel und erzeugt JPEG-Vorschauen. Profilbilder werden auf maximal 1.800 Pixel Kantenlänge umgerechnet. Alben bewahren die Originale inklusive eventuell vorhandener Standortdaten auf. PyAV prüft den Videocontainer, die Auflösung (bis 36 Megapixel je Bild) und dekodiert ein Bild für die Vorschau. Es findet keine vollständige Konvertierung oder Schadsoftwareprüfung statt. Die Wiedergabe hängt vom Codec und Browser ab. Als Austauschformat eignet sich MP4 mit H.264. HEIC-Fotos zuerst als JPEG exportieren.

## Daten erhalten und bereitstellen

- Die SQLite-Datei heißt `familie.sqlite3`. Tabellen sind `members`, `relations`, `albums`, `media`, `sessions`, `attempts` und `markers`. SQLite erzeugt im laufenden Betrieb eventuell Begleitdateien. Medien liegen im Unterordner `medien`. Die Datenbank enthält nur Verweise auf die Dateien.
- Für ein Backup den Server stoppen und den ganzen Ordner `data/familie` mit Bildern, Videos und Datenbank an einen geschützten Ort kopieren. Die Datei `.env` getrennt und vertraulich sichern. Für die Wiederherstellung den Server stoppen, den bisherigen Ordner umbenennen, die gesicherte Kopie an denselben Ort setzen und ohne `--demo` starten. Bei älteren Kopien danach die Zugangswerte erneuern, weil die Datenbank auch Sitzungen enthält.
- HTML, CSS und JavaScript unter `dist` sind öffentlich lesbar. Eigene Bilder oder die `.env` gehören ausschließlich in die privaten Bereiche. Das heruntergeladene Projekt enthält die Ausgangsversion, keine später eingegebenen Daten.
- Der lokale Betrieb verwendet eine gemeinsame Familienantwort. Jede Person mit dieser Antwort kann die gespeicherten Angaben lesen und ändern. Die Website kann Änderungen keiner individuellen Person zuweisen.
- Für einen Internetbetrieb die Ausgangsantworten ersetzen, einen abgesicherten Zugang (z. B. private Netzwerkfreigabe oder individuelle Konten) vorsehen, HTTPS mit sicherem Cookie einrichten und einen Reverse-Proxy mit festgelegten Hostnamen, korrekter Client-IP und Upload-Limits konfigurieren. Nur die Webanwendung freigeben. Bei externer Bereitstellung `.env`, Daten und Sicherungen vor direktem Zugriff schützen. Medieninhalte für einen erweiterten Nutzerkreis prüfen und ggf. Metadaten entfernen. Speicherplatz, Wiederherstellung, Updates und Protokollierung einplanen. Vor der Veröffentlichung gerade Anmeldung, Uploads, Löschschutz und Wiederherstellung in der Zielumgebung überprüfen.
- Das Projekt ist für einen einzelnen lokalen Server ausgelegt. Bei mehreren Servern wären gemeinsamer Medienspeicher und eine dafür geeignete Datenbank nötig. Schemaänderungen an bestehenden Archiven erfordern eine gezielte Migration.

## Häufige Stolpersteine

| Meldung oder Beobachtung | Abhilfe |
| --- | --- |
| `can't open file ... start.py` | In den entpackten Ordner wechseln, in dem `start.py` sichtbar ist. |
| `No module named venv` | Eine vollständige Python-Installation mit venv und pip verwenden. |
| Installation findet kein passendes Paket | Python 3.12 oder 3.13 in 64 Bit verwenden. Nach Wechsel von Python die alte `.venv` umbenennen und neu starten. |
| Weiße Seite beim Doppelklick auf HTML | Die Adresse mit Port 8000 im Browser öffnen. Der Python-Prozess muss laufen. |
| Admin-Freigabe fehlt | Im richtigen Ordner `--admin` ausführen und den Server danach neu starten. |
| Albumvideo wird nicht abgespielt | Original herunterladen oder in einem kompatiblen Browser öffnen. |
| Profil wurde inzwischen geändert | Eigene Änderungen kurz notieren, das Profil neu laden und die Angaben abgleichen. |

Die Abbildungen, Porträts und Albumfotos sind KI-generiert. Alle Beispieldaten sind fiktiv. Das Demo-Video ist eine Diashow der vier Beispielbilder. Die Schriften Fraunces und DM Sans sowie die Symbole von Lucide werden lokal ausgeliefert. Lizenztexte stehen im Ordner `licenses`.
