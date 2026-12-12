"""Setzt die komplette Website aus seite/ und geheim/ wieder zusammen (läuft in der GitHub Action).

Aufruf: GEHEIM_SCHLUESSEL=... python3 werkzeug/entschluesseln.py <Zielordner>
"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import ausgeschlossen, entschluesseln, schluessel_lesen, sha256  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    ziel = sys.argv[1]
    schluessel = schluessel_lesen()
    shutil.rmtree(ziel, ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "seite"), ziel)

    with tempfile.TemporaryDirectory() as tmp:
        entschluesseln(schluessel, os.path.join(REPO, "geheim", "inhalt.json.gpg"),
                       os.path.join(tmp, "inhalt.json"))
        with open(os.path.join(tmp, "inhalt.json")) as f:
            inhalt = json.load(f)

    for pfad, e in inhalt.items():
        if ausgeschlossen(pfad) or ".." in pfad.split("/") or pfad.startswith("/"):
            raise SystemExit(f"Unerlaubter Pfad im Inhaltsverzeichnis: {pfad}")
        datei = os.path.join(ziel, pfad)
        os.makedirs(os.path.dirname(datei), exist_ok=True)
        entschluesseln(schluessel, os.path.join(REPO, "geheim", e["blob"]), datei)
        if sha256(datei) != e["sha256"]:
            raise SystemExit(f"Prüfsumme stimmt nicht: {pfad}")

    # Doppelte Absicherung: Serverdaten dürfen nie im Upload liegen
    for wurzel, _, dateien in os.walk(ziel):
        for d in dateien:
            rel = os.path.relpath(os.path.join(wurzel, d), ziel).replace(os.sep, "/")
            if ausgeschlossen(rel):
                raise SystemExit(f"Geschützte Datei im Upload gefunden: {rel}")
    print(f"Website zusammengesetzt: {len(inhalt)} verschlüsselte Dateien + öffentlicher Teil.")


if __name__ == "__main__":
    main()
