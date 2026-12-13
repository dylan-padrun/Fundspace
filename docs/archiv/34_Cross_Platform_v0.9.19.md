# Fundspace v0.9.19 – Cross-Platform Support (Release Candidate)

## Freigegebener Umfang
Basis: v0.9.17-rc.2. Ein gemeinsamer Quellcode und ein ZIP für Windows, macOS und Linux. Das separat geplante Paket v0.9.18 (Datenbank-QA, vollständige Backup-/Restore- und Belastungstests) ist nicht Bestandteil dieses Releases und bleibt offen. Keine weiteren Funktionen, kein UI-Redesign, keine Änderungen an SQLite-Schema, Migration, Registerlogik oder KI-Bewertung. Keine zusätzlichen Abhängigkeiten in requirements.txt.

## Installation und lokale Daten
| System | Installation | Start | Datenordner | Passwortspeicher |
|---|---|---|---|---|
| Windows | Installieren.bat | Starten.bat | `%LOCALAPPDATA%\FundraisingFinderData` | Windows Credential Manager |
| macOS | Installieren.command | Starten.command | `~/Library/Application Support/Fundspace` | Apple Keychain |
| Linux | `sh install.sh` | `sh start.sh` | `~/.local/share/fundspace` oder `$XDG_DATA_HOME/fundspace` | Secret Service |

Empfohlen Python 3.12. Auf macOS bei Bedarf im Terminal `sh Installieren.command` und `sh Starten.command`; für Doppelklick können die Ausführungsrechte mit `chmod +x Installieren.command Starten.command` gesetzt werden. Linux benötigt Python venv, D-Bus und einen verfügbaren und entsperrten Secret-Service-Schlüsselbund. Das gemeinsame Installationsskript legt die lokale virtuelle Umgebung an, installiert die bestehenden Abhängigkeiten und bezieht wie bisher die Fonts zur Installation; Ersatzschriften bei fehlendem Bezug. Der Start aktiviert/verifiziert zuerst SQLite und startet erst danach Streamlit auf 127.0.0.1 ohne Nutzungsstatistik. Paket- und Fontbezug benötigen ggf. Internet. Ollama separat installieren, falls gewünscht.

`platform_support.py` wählt den Pfad und das explizite sichere Keyring-Backend. Der Windows-Datenpfad und die bestehende Service-ID `FundraisingFinder` bleiben erhalten. Kein Rückfall auf unsichere oder Klartext-Backends, keine Passwortausgabe. Für Linux sind nur absolute XDG_DATA_HOME-Pfade zulässig; relative Werte werden gemäss XDG-Konvention ignoriert. Die vorhandenen POSIX- und Windows-Dateisperren werden unverändert weiterverwendet. Neue Installationen erzeugen eine eigene leere SQLite-Datenbank (Schema 2). Frühere inoffizielle Unix-Installationen unter `~/FundraisingFinderData` werden nicht automatisch verschoben; Datenübertragung zwischen Betriebssystemen ist nicht Teil des Pakets. Passwortspeicher sind lokal und nicht übertragbar.

## Datenschutz und Git
Keine Arbeitsdaten im ZIP; nur versionierte Software, Dokumentation und synthetische Tests. Neue Nutzer erhalten keine Recherchen, Profile, Bewertungen oder Zugangsdaten des bisherigen Nutzers. Arbeitsdaten und Backups bleiben ausserhalb des Quellcodes. Die neue Pfadbenennung der Sicherungen wird in .gitignore berücksichtigt. Die historische Git-Historie bleibt privat; kein Upload und keine Historienumschreibung. Das ZIP ist ebenfalls ein Entwicklungsartefakt, keine gesondert geprüfte öffentliche Veröffentlichung. Vor Veröffentlichung ist die vollständige Datenschutz-/Geheimnisprüfung des öffentlichen Quellcode-Stands notwendig.

## Offline-Qualitätssicherung
- 231 Tests im unveränderten Ausgangsstand bestanden.
- 247 Tests im neuen Stand bestanden, 16 zusätzliche Tests; 0 Fehler. Ein Streamlit-Modul (8 Testfälle) wurde mangels Streamlit übersprungen.
- Pfadauswahl für drei Plattformen, sichere Backend-Auswahl und Fehlerfälle (simulierte Keyring-Backends), Unix-Installations- und Startskripte (simulierte Interpreter, tatsächliche Shell-Ausführung unter Linux), Pfade mit Leerzeichen, Abbruch bei gescheiterter Migration/Installation und Schrift-Fallback geprüft.
- Tatsächliche SQLite-Neuinitialisierung unter Linux mit isoliertem XDG-Datenordner und erneutem Start geprüft; leere Rechercheliste, Integritätsprüfung erfolgreich.
- Keine echten Registerabfragen, keine echte KI-Inferenz, keine Paket- oder Fontdownloads für die Tests. Keyring und Streamlit im Prüfcontainer nicht installiert. Echte Windows-/macOS-/Linux-Desktop-Installation, System-Schlüsselbünde, Browser und Hardware-/Ollama-Kompatibilität bleiben abzunehmen. Keine Freigabe als Produktivversion.
