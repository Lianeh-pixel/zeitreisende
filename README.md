# Gesellschaft der Zeitreisenden – Website

Dieses Repository lädt die Website **rheinland-pnp.de/Zeitreisende** automatisch auf Strato hoch.
Jeder Push auf `main` startet die Action „Website auf Strato hochladen“. Sie lässt sich auch von Hand
starten: Reiter **Actions** → „Website auf Strato hochladen“ → **Run workflow**.

## Was hier öffentlich lesbar ist

- `seite/` – nur die Seiten, die ohnehin ohne Link auf der Website stehen (Startseite, Einladung,
  Gesellschaft, Abend, Anwesende, Schriften/Bilder, `prolog.php`, `termin.php`).
- `geheim/` – alles andere **verschlüsselt** (AES-256): Gastseiten mit ihren Link-Kennungen,
  Admin-Bereich, alle Downloads (Auflösung, Rollenhefte, Beweise), Prolog-Depeschen.
  Dateinamen und Inhalt sind ohne den Schlüssel nicht lesbar.

## Was nie angefasst wird

Auf dem Server wird **nichts gelöscht**. Diese Dateien liegen nicht im Repository und werden nie
hochgeladen: `setup.php`, `passwort.php`, `termin.php`, `besetzung.php`, `gaeste.php`, `todo.php`,
`mitbringen.php`, `sperre.json` im Ordner `admin/daten-…/` (Ersteinrichtung, altes Passwort, Termin, Besetzung,
Gästeliste, Häkchen, Fingerfood, Anmeldesperre).

Der Admin-Bereich meldet mit einem festen Code an (nur sein Hash steht verschlüsselt in `admin/index.php`),
nach 5 Fehlversuchen je Gerät bzw. 50 insgesamt ist die Anmeldung 15 Minuten gesperrt. Original-Dateien („Original - …“) kommen nie ins Paket.

## Geheime Einstellungen (Settings → Secrets and variables → Actions)

| Name | Inhalt |
|---|---|
| `SFTP_HOST` | SFTP-Server (derselbe Wert wie in den anderen Projekten) |
| `STRATO_BENUTZER` | SFTP-Benutzername bei Strato |
| `STRATO_PASSWORT` | Passwort dieses SFTP-Zugangs |
| `GEHEIM_SCHLUESSEL` | Schlüssel zum Entschlüsseln von `geheim/` |

Optional unter **Variables**: `ZIELORDNER` (Standard `hauptseite/Zeitreisende`). Der Upload bricht ab,
wenn dort keine bestehende Zeitreisende-Website (mit `admin/`) liegt.

## Neue Fassung einspielen (macht Claude)

```
GEHEIM_SCHLUESSEL_DATEI=<schluessel.txt> python3 werkzeug/aktualisieren.py <Zeitreisende-Komplett.zip>
git add -A && git commit && git push
```

Nur geänderte Dateien werden neu verschlüsselt. Eine komplette Neueinrichtung (Server-Ordner
gelöscht) geht weiterhin über das Komplett-ZIP, weil `setup.php` nie über GitHub kommt.
