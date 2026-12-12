"""Legt eine fertig gebaute Website (Ordner "Zeitreisende" oder Komplett-ZIP) ins Repo.

Öffentliche Seiten landen lesbar unter seite/, alles andere (Gastseiten mit
Link-Kennungen, Admin-Bereich, Downloads, Prologe) verschlüsselt unter geheim/.
Unveränderte Dateien werden nicht neu verschlüsselt, damit das Repo klein bleibt.

Aufruf:
  GEHEIM_SCHLUESSEL_DATEI=/pfad/zum/schluessel.txt \
    python3 werkzeug/aktualisieren.py <Zeitreisende-Ordner oder Komplett.zip>
"""
import json
import os
import shutil
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import (ausgeschlossen, blobname, entschluesseln, oeffentlich,  # noqa: E402
                       schluessel_lesen, sha256, verschluesseln)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEITE = os.path.join(REPO, "seite")
GEHEIM = os.path.join(REPO, "geheim")
INHALT = os.path.join(GEHEIM, "inhalt.json.gpg")


def quelle_finden(arg: str, tmp: str) -> str:
    if arg.endswith(".zip"):
        with zipfile.ZipFile(arg) as z:
            z.extractall(tmp)
        arg = tmp
    if os.path.isdir(os.path.join(arg, "Zeitreisende")):
        arg = os.path.join(arg, "Zeitreisende")
    if not os.path.isfile(os.path.join(arg, "index.html")) or not os.path.isdir(os.path.join(arg, "admin")):
        raise SystemExit(f"{arg} sieht nicht nach dem Website-Ordner Zeitreisende aus.")
    return arg


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    schluessel = schluessel_lesen()
    with tempfile.TemporaryDirectory() as tmp:
        quelle = quelle_finden(sys.argv[1], os.path.join(tmp, "zip"))

        alt = {}
        if os.path.exists(INHALT):
            entschluesseln(schluessel, INHALT, os.path.join(tmp, "inhalt.json"))
            with open(os.path.join(tmp, "inhalt.json")) as f:
                alt = json.load(f)

        neu, oeff, uebersprungen = {}, [], []
        os.makedirs(GEHEIM, exist_ok=True)
        for wurzel, _, dateien in os.walk(quelle):
            for d in dateien:
                voll = os.path.join(wurzel, d)
                pfad = os.path.relpath(voll, quelle).replace(os.sep, "/")
                if ausgeschlossen(pfad):
                    uebersprungen.append(pfad)
                    continue
                if oeffentlich(pfad):
                    oeff.append((pfad, voll))
                    continue
                h = sha256(voll)
                blob = blobname(schluessel, pfad)
                if not (alt.get(pfad, {}).get("sha256") == h and os.path.exists(os.path.join(GEHEIM, blob))):
                    verschluesseln(schluessel, voll, os.path.join(GEHEIM, blob))
                neu[pfad] = {"blob": blob, "sha256": h}

        # Öffentlichen Teil komplett ersetzen
        shutil.rmtree(SEITE, ignore_errors=True)
        for pfad, voll in oeff:
            ziel = os.path.join(SEITE, pfad)
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            shutil.copy2(voll, ziel)

        # Verwaiste verschlüsselte Dateien entfernen
        benutzt = {e["blob"] for e in neu.values()} | {"inhalt.json.gpg"}
        for d in os.listdir(GEHEIM):
            if d not in benutzt:
                os.unlink(os.path.join(GEHEIM, d))

        with open(os.path.join(tmp, "inhalt.json"), "w") as f:
            json.dump(neu, f, ensure_ascii=False, indent=0, sort_keys=True)
        if neu != alt or not os.path.exists(INHALT):
            verschluesseln(schluessel, os.path.join(tmp, "inhalt.json"), INHALT)

    geaendert = sum(1 for p, e in neu.items() if alt.get(p, {}).get("sha256") != e["sha256"])
    entfernt = len(set(alt) - set(neu))
    print(f"Öffentlich: {len(oeff)} Dateien, verschlüsselt: {len(neu)} "
          f"({geaendert} neu/geändert, {entfernt} entfernt).")
    if uebersprungen:
        print("Nicht übernommen (Serverdaten/Originale):", ", ".join(sorted(uebersprungen)))


if __name__ == "__main__":
    main()
