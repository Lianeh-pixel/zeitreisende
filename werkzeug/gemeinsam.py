"""Gemeinsame Regeln für Aktualisieren (in der Claude-Sitzung) und Entschlüsseln (in der GitHub Action)."""
import hashlib
import hmac
import os
import re
import subprocess
import tempfile

# Diese Dateien liegen nur auf dem Server und werden NIE ins Repo gelegt oder hochgeladen.
# (Ersteinrichtung, Passwort, Termin, Besetzung, Gästeliste, Häkchen, Fingerfood, Anmeldesperre)
SERVERDATEN = re.compile(
    r"^admin/daten-[^/]+/((setup|mitbringen|passwort|besetzung|termin|gaeste|todo|tl-geheim)\.php|sperre\.json)$"
)
# Originale gehören nicht auf die Website.
ORIGINALE = re.compile(r"(^|/)Original - [^/]*$")

# Öffentlich lesbar im Repo: nur, was ohnehin ohne Link auf der Website steht.
OEFFENTLICH = re.compile(r"^(\.htaccess|[^/]+\.html|prolog\.php|termin\.php|assets/.+)$")


def ausgeschlossen(pfad: str) -> bool:
    return bool(SERVERDATEN.search(pfad) or ORIGINALE.search(pfad))


def oeffentlich(pfad: str) -> bool:
    return bool(OEFFENTLICH.match(pfad))


def blobname(schluessel: str, pfad: str) -> str:
    """Fester, aber nicht erratbarer Dateiname für eine verschlüsselte Datei."""
    return hmac.new(schluessel.encode(), pfad.encode(), hashlib.sha256).hexdigest()[:32] + ".gpg"


def sha256(datei: str) -> str:
    h = hashlib.sha256()
    with open(datei, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _gpg(schluessel: str, args: list[str]) -> None:
    with tempfile.NamedTemporaryFile("w", delete=False) as pf:
        pf.write(schluessel)
        pw = pf.name
    try:
        subprocess.run(
            ["gpg", "--batch", "--yes", "--quiet", "--pinentry-mode", "loopback",
             "--passphrase-file", pw, *args],
            check=True,
        )
    finally:
        os.unlink(pw)


def verschluesseln(schluessel: str, quelle: str, ziel: str) -> None:
    _gpg(schluessel, ["--symmetric", "--cipher-algo", "AES256", "--compress-algo", "none",
                      "-o", ziel, quelle])


def entschluesseln(schluessel: str, quelle: str, ziel: str) -> None:
    _gpg(schluessel, ["--decrypt", "-o", ziel, quelle])


def schluessel_lesen() -> str:
    s = os.environ.get("GEHEIM_SCHLUESSEL", "").strip()
    if not s:
        datei = os.environ.get("GEHEIM_SCHLUESSEL_DATEI", "")
        if datei:
            with open(datei) as f:
                s = f.read().strip()
    if not s:
        raise SystemExit("GEHEIM_SCHLUESSEL fehlt (GitHub Secret bzw. Umgebungsvariable).")
    return s
