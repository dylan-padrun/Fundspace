# Fundspace 0.9.22-rc.2 – lokales Recherchewerkzeug

Fundspace ist eine lokale Anwendung für Windows, macOS und Linux (Plattformabnahme offen) zur Recherche potenzieller Geldgeber für gemeinnützige Vereine. Amtliche Registerdaten werden lokal gespeichert; die freiwillige KI-Bewertung erfolgt über ein ausgewähltes lokales Ollama-Modell. Das Ergebnis lässt sich als Excel herunterladen. Diese Version ist noch keine Produktivfreigabe.

## Installation und sicherer Versionswechsel

1. Alle laufenden Recherchen pausieren und die KI-Bewertung beenden. Alle alten Fundspace-Instanzen vollständig schliessen (auch das Server-Konsolenfenster).
2. Bei einem Update den gesamten bisherigen lokalen Datenordner (siehe Tabelle unten) an einen geschützten lokalen Ort kopieren. Vorhandene Sicherungen nicht überschreiben. Das Zefix-Passwort liegt im System-Schlüsselbund; es ist nicht Bestandteil dieser Sicherung.
3. Das neue ZIP vollständig in einen neuen Ordner entpacken. Python 3.12 installieren, sofern noch nicht vorhanden. Das Installationsskript für das Betriebssystem gemäss Tabelle unten ausführen. Die lokale `.venv` wird angelegt und die Abhängigkeiten installiert. Paket- und Schriftbezug können eine Internetverbindung erfordern; dabei erfolgen keine Registerabfragen.
4. Das passende Startskript ausführen. Es aktiviert und prüft zuerst SQLite und startet anschliessend die lokale Webanwendung. Fundspace ist nur unter `http://127.0.0.1:8501` auf diesem Gerät erreichbar; öffne diese Adresse im Browser. Nur eine Programminstanz pro Datenordner verwenden. Bei vorhandenen Altdaten bestätige im Konsolenfenster mit `j`, dass alle alten Fundspace-Prozesse geschlossen sind. Fundspace sichert den Originalordner automatisch und aktiviert die Datenbank erst nach Prüfung. Keine Dateien aus dem alten Programmordner kopieren.
5. Version in der Fussleiste kontrollieren. Bei einem Fehler alle Instanzen schliessen und den neueren Arbeitsstand separat sichern. Der vorherige Streamlit-Stand ist im lokalen Git-Verlauf verfügbar; nicht beide Programmversionen gleichzeitig auf demselben Datenordner starten. Bei beschädigten Dateien keine leeren Ersatzdateien anlegen.

| Plattform | Installation | Start | Lokaler Datenordner | Passwortspeicher |
|---|---|---|---|---|
| Windows | `Installieren.bat` | `Starten.bat` | `%LOCALAPPDATA%\FundraisingFinderData` | Windows Credential Manager |
| macOS | `Installieren.command` | `Starten.command` | `~/Library/Application Support/Fundspace` | Apple Keychain |
| Linux | `sh install.sh` | `sh start.sh` | `~/.local/share/fundspace` (oder `$XDG_DATA_HOME/fundspace`) | Secret Service |

macOS: Im entpackten Ordner im Terminal bei Bedarf `sh Installieren.command` und `sh Starten.command` ausführen. Für Doppelklick bei fehlenden Ausführungsrechten `chmod +x Installieren.command Starten.command` verwenden. Python 3.12 muss als `python3` verfügbar sein. Linux benötigt Python mit `venv`, eine grafische Sitzung mit D-Bus und einen eingerichteten/entsperrten Secret-Service-kompatiblen Schlüsselbund (z. B. GNOME Keyring). Die Anwendung speichert keine Passwörter in Klartext und fällt nicht auf unsichere Backends zurück. Windows-Pfad und Schlüsselbund-Kennung bleiben unverändert. Neue macOS-/Linux-Installationen beginnen mit eigener leerer Datenbank; keine automatische Übertragung von Daten oder Passwörtern zwischen Betriebssystemen. Frühere inoffizielle Unix-Installationen können unter `~/FundraisingFinderData` liegen; diese werden nicht automatisch verschoben oder gelöscht.

Ollama ist optional und muss für KI-Bewertungen separat installiert und gestartet sein. Fundspace lädt keine Modelle selbst herunter. Ohne KI sind Registerrecherche und Excel-Export möglich.

## Oberfläche und Navigation

Oben: **Recherche** und **KI-Bewertungen**; Profile und Einstellungen sind kompakt daneben erreichbar. Unter Recherche gibt es die Laschen **Meine Recherchen** und **Neue Recherche**. «Meine Recherchen» ist der Einstieg. Unten stehen lokale Konfiguration und Version. «Zefix-Zugang hinterlegt» ist keine aktuelle Verbindungsbestätigung. Im Wizard steht die Schrittnavigation links und die aktuelle Aufgabe rechts. Bereits erreichte Schritte sind anwählbar. Zurückgehen erhält gültige Eingaben; Änderungen machen abhängige Schritte ungültig.

## Neue Recherche

1. Gemeinden aus dem amtlichen Katalog auswählen. Massgebend ist der eingetragene Sitz, nicht jeder tatsächliche Standort.
2. Rechtsformen mit Chips auswählen. **Standardmässig keine Rechtsform ausgewählt.** «Alle auswählen» ist eine ausdrückliche Aktion; mindestens eine Rechtsform ist erforderlich.
3. Abrufgeschwindigkeit pro Recherche auswählen (Schonend 10 s voreingestellt; Standard 5 s, besonders schonend 30 s, individuell 5–120 s). Trefferzahl bewusst ermitteln. LINDAS zählt passende unterschiedliche Registerkennungen; dies ist weder eine Liste aller Organisationen im Gebiet noch eine Anzahl potenzieller Geldgeber.
4. Umfang wählen (alle gefundenen Einträge oder eine Höchstzahl). Das Limit betrifft verarbeitete Registereinträge, nicht garantierte gespeicherte Organisationen.
5. Angaben und Abrufgeschwindigkeit prüfen, dann Recherche ausdrücklich starten. Die Geschwindigkeit bleibt im Auftrag gespeichert und gilt auch bei der Fortsetzung. Keine automatischen PublicREST-Detailabfragen; der regionale Import nutzt LINDAS.

Bei fehlendem Zefix-Zugang bzw. fehlenden Katalogen ist eine einmalige Einrichtung erforderlich. «Verbindung prüfen» und «Amtliche Auswahllisten aktualisieren» sind echte Registeraktionen. Nur bei Bedarf auslösen.

Eine Registeranfrage gleichzeitig; reguläre Abstände werden intern eingehalten. Keine pauschale 60-Sekunden-Sperre, kein Sperr-Countdown und keine Schaltfläche zur Wartezeitaktualisierung. HTTP 429/503 unterbrechen den Auftrag; eine ausdrückliche Retry-After-Vorgabe wird weiterhin eingehalten. Bereits gespeicherte aktive Altfristen bleiben aus Sicherheitsgründen bis zum Ablauf erhalten, da ältere Versionen eigene und serverseitige Fristen nicht getrennt gespeichert haben. Katalogpflege nutzt 10 Sekunden; lokale KI und Excel werden nicht verzögert. Die Werte sind interne Abstände, keine amtlich bestätigten Anbieterlimiten.

## Meine Recherchen

Gespeicherte Recherche öffnen, Fortschritt und Status prüfen. Während eines Downloads kann pausiert werden; eine bereits laufende HTTP-Anfrage wird gegebenenfalls erst abgeschlossen. Fortsetzung nach Abbruch oder Neustart nur manuell. Die auftragsbezogene Abrufgeschwindigkeit wird angezeigt; ältere Aufträge ohne Auswahl nutzen 10 Sekunden. Ein gestarteter Worker kann weiterlaufen, solange der lokale Fundspace-Server läuft, auch wenn die Browserseite geschlossen wurde; zum Beenden zuerst pausieren und danach das Server-Konsolenfenster schliessen.

Organisationen manuell ergänzen, wenn sie nicht im Register enthalten sind. Die Herkunft bleibt kenntlich. «Excel herunterladen» exportiert alle gespeicherten Organisationen ohne profilbezogene Bewertungen, unabhängig vom Suchfilter. Fehlende Zwecktexte bleiben leer; Teilbestände werden ausgewiesen.

## Vereinsprofile und KI-Bewertungen

Unter Vereinsprofile einen Namen und ein textlesbares PDF hinterlegen oder ein vorhandenes Profil ersetzen. PDF-Änderungen machen betroffene Bewertungen veraltet, andere Vereinsprofile bleiben getrennt. Gescannte oder verschlüsselte PDFs werden nicht automatisch per OCR verarbeitet.

Unter **KI-Bewertungen** wählst du eine gespeicherte Recherche, ein Vereinsprofil und den Umfang auf derselben Seite. Voreingestellt sind unbewertete Organisationen. Du kannst auch alle, nur veraltete oder nur fehlgeschlagene Fälle wählen. Ergebnisse und Excel-Download erscheinen direkt nach der Auswahl. Ein neuer Lauf beginnt erst mit der Startschaltfläche. Die Auswahl bleibt für weitere Läufe erhalten. Die KI-Bewertung läuft synchron, ohne Pausenfunktion. Einzelne ungültige Antworten werden kontrolliert behandelt; bei Systemfehlern bleibt der bisherige Stand erhalten.

Drei fachliche Kategorien: Geeignet, Weitere Abklärung erforderlich, Nicht geeignet. Technische Zustände: Nicht bewertet, Bewertung fehlgeschlagen, Bewertung veraltet. Keine Punkte. Begründung maximal zwei kurze Sätze (320 Zeichen); bei weiterer Abklärung zusätzlich eine konkrete Prüfhandlung (240 Zeichen). Ein regionaler Bezug kann ein plausibler Ansatz sein, aber der Sitz belegt kein Fördergebiet oder Förderengagement. Eignung bedeutet Kontaktpriorität, keine Förderzusage. Die KI interpretiert das gesamte Vereinsprofil und den vollständigen Zweck. Nur eindeutig deklarierte Ausschlüsse (`Ausschluss: <vollständiger Zweck>`) mit vollständiger normalisierter Übereinstimmung werden lokal entschieden; allgemeine Ethikregeln und mehrdeutige Zwecke bleiben Aufgabe der KI.

**Update von vier auf drei Kategorien:** Frühere Bewertungen werden durch die neue Regelversion als veraltet angezeigt, nicht automatisch umgedeutet oder gelöscht. Wähle bewusst «Nur veraltete Bewertungen» für eine Neubewertung. Die ursprünglichen Kategorien und Begründungen bleiben in SQLite erhalten, nach Neubewertung in der Historie. Keine automatische Inferenz oder Schema-Migration. Die fachliche Modellabnahme ist vor v1.0 erforderlich.

## Einstellungen

- **Zefix-Zugang:** Der Benutzername bleibt in lokalen Einstellungen, das Passwort im sicheren System-Schlüsselbund unter `FundraisingFinder`. Bei bestehendem Windows-Zugang ist keine erneute Einrichtung notwendig.
- **Lokale KI:** Ollama lokal starten, Modellliste aktualisieren, ein geeignetes lokales Textmodell wählen und ausdrücklich speichern. Der bisherige Standard ist qwen3:8b; durch explizites Speichern wird zusätzlich dessen Digest gebunden. Erkennbare Cloud- und reine Embedding-Modelle werden ausgeschlossen. Bei Modellwechsel oder geänderter Identität werden nicht passende Bewertungen veraltet; keine automatische Neubewertung. Modell während des Laufs nicht wechseln, auch nicht extern in Ollama. Die lokale Modellprüfung garantiert weder fachliche Qualität noch eine vollständig netzwerkisolierte Ollama-Installation. Ollamas Cloud-Funktion kann separat deaktiviert werden.

## Excel und Datenhaltung

**SQLite:** Ab v0.9.17 werden die Anwendungsdaten in `fundspace.db` (Schema-Version 2) gespeichert. Der Launcher erstellt beim ersten Start eine verifizierte Sicherung, importiert die vorhandenen Arbeitsstände und aktiviert SQLite erst nach Prüfung. Ab RC 2 entfernt der Launcher nach bestätigter Migration und erneutem Prüfsummenvergleich die übernommenen, unveränderten JSON-/JSONL-Dateien aus dem aktiven Datenordner. Die bestehende lokale Sicherung bleibt erhalten; unbekannte oder geänderte Dateien werden nicht gelöscht. Keine parallelen Schreibvorgänge in zwei Speicher. Details, Grenzen und Rückkehrverfahren: [Datenmigration v0.9.17](docs/32_Data_Migration_v0.9.17.md).

Sechs Nutzspalten: Organisation, Rechtsform / Typ, Ort, Zweck / Tätigkeit, Bewertung, Begründung. Das sichtbare Zusatzblatt Informationen enthält Rechercheparameter, Stand und Quellenhinweise. Technische Blätter sind ausgeblendet. Formeleinschleusung wird verhindert, ungültige XML-Zeichen werden nur in der Exportkopie ersetzt. Excel ist eine Ausgabe, kein führender Datenbestand. Änderungen in Excel werden nicht importiert.

Arbeitsdaten: SQLite in `fundspace.db` im betriebssystemspezifischen Datenordner (siehe Installation). Ergebnisse, Fortschritt und Bewertungen werden transaktional gespeichert. Die PDF-Dossiers bleiben separate lokale Dateien. Frühere JSON-/JSONL-Dateien werden nicht weitergeschrieben. Rückkehr zur alten Version nur mit konsistentem gesicherten Altbestand; neue SQLite-Änderungen werden nicht automatisch zurückübertragen. Öffentliche Registerdaten dürfen bis 24 Stunden lokal wiederverwendet werden; keine Wiederverwendung privater Notizen oder Bewertungen anderer Recherchen. Schriften aus lokalem `font-cache/`, keine Laufzeit-Schriftdownloads. Keine Arbeitsdaten, PDFs, Zugangsdaten, Excel-Exporte oder Fontdateien in Git. Die vollständige historische Git-Historie bleibt privat: ältere Textberichte enthalten projektbezogene Angaben. Vor einer Veröffentlichung ist ein separat geprüfter, bereinigter Quellcode-Stand ohne private Historie erforderlich. `.gitignore` schützt nicht vor erzwungenen Adds oder bereits versionierten Inhalten.

## Entwicklung, Dokumentation und Abnahme

Aktueller technischer Stand: `v0.9.22-rc.2`, Abnahme offen. Die neue dreistufige KI-Bewertung und ihr lokaler Modellvergleich sind technisch offline geprüft; echte KI-Inferenz, Bibliotheks- und Plattformabnahme bleiben offen. Siehe [KI-Optimierung und Testplan](docs/41_AI_Assessment_Optimisation_v0.9.22-rc.2.md). QA-01 und QA-02 wurden nach ausdrücklicher Freigabe korrigiert. Die Startprüfung erkennt ungültige JSON-Nutzlasten in SQLite; bei Fehler bleibt die Datenbank unverändert. Profiltexte unter bestehenden Versionskennungen werden nicht überschrieben. Keine produktive Abnahme. Siehe [Datenbankprüfbericht](docs/35_Database_QA_v0.9.20.md) und [Korrekturbericht](docs/36_Database_Corrections_v0.9.20-rc.2.md). Historische Konzept- und Release-Dokumente bleiben nachvollziehbar; bei Widersprüchen gelten die zuletzt freigegebenen Regeln in AGENTS.md, dieses Handbuch und die aktuellen Release-Dokumente. Eine ältere Beschreibung von Scores, Sidebar oder vorausgewählten Rechtsformen ist nicht mehr massgebend.

| Thema | Dokument |
|---|---|
| Architektur und Daten | [Technische Architektur](docs/06_Technical_Architecture.md), [Datenmodell](docs/05_Data_Model.md), [aktueller Stand und Audit](docs/27_Final_Quality_Assurance_v0.9.13.md) |
| Design | [Designsystem](docs/08_UI_UX_Design_System.md), [vertikaler Wizard](docs/25_Vertical_Wizard_v0.9.11.md), [Textauswahl](docs/24_Navigation_UI_Simplification_v0.9.10.md), [klassische Laschen](docs/30_Classic_Navigation_v0.9.15.md) |
| KI | [Aktuelles Regelwerk und Testplan](docs/41_AI_Assessment_Optimisation_v0.9.22-rc.2.md), [80 neue Referenz-Sollwerte](docs/42_Reference_Catalogue_v0.9.22-rc.2.md), [historischer Vierkategorien-Katalog](docs/21_Reference_Catalogue_v0.9.7.md), [Modellauswahl](docs/26_Local_Model_Selection_v0.9.12.md) |
| Schnittstellen | [Registerkonzept](docs/12_Register_Research_v0.8.0.md), [Schnittstellenschutz](docs/22_Schnittstellenschutz_v0.9.8.md) |
| Entwicklung | [AGENTS.md](AGENTS.md), [Git-Workflow](docs/11_Git_Workflow.md), [CHANGELOG.md](CHANGELOG.md) |
| Plattformunterstützung | [Cross-Platform v0.9.19](docs/34_Cross_Platform_v0.9.19.md) |
| Freigabe und Weiterentwicklung | [Abnahme und Roadmap](docs/28_Produktivabnahme_Roadmap.md) |

Automatisierte Tests: `python -m pytest -q -rs` im Projektordner (pytest separat erforderlich). Lokaler synthetischer Benchmark: `set PYTHONPATH=src` und `python scripts\qa_benchmark.py 100 1000 5000 10000`. Der Benchmark verwendet temporäre Testdaten und simulierte Modellantworten; keine Registerabfragen und kein echter Modellaufruf.

Die Linux-Offline-Tests mit simulierten Schlüsselbünden ersetzen keine praktische Installation unter Windows, macOS oder einer Linux-Desktop-Sitzung, Browser-/Tastaturprüfung, echte Modellinferenz oder Prüfung der tatsächlichen Registerabdeckung. Die Abhängigkeiten sind in Versionsbereichen definiert; reproduzierbare Windows-Installation und vollständige Sicherheitsprüfung externer Komponenten sind nicht nachgewiesen. Registerangaben ohne Gewähr und nicht rechtsverbindlich.


## Optional mit OpenAI bewerten

1. Unter **Einstellungen → KI-Anbieter** OpenAI API auswählen und die Auswahl speichern.
2. Einen [API-Schlüssel für dein OpenAI-Projekt](https://platform.openai.com/api-keys) unter **OpenAI-Verbindung** hinterlegen. Die API wird über das API-Projekt abgerechnet. Mit **Modellzugriff prüfen** lässt sich der Zugriff ohne Bewertungsdaten prüfen.
3. Unter **Vereinsprofile** ein textlesbares Vereins-PDF ohne sensible Daten hinterlegen.
4. Die Seite **KI-Bewertungen** öffnen. Den Hinweis zur Datenübermittlung beachten und **Mit OpenAI bewerten** wählen. Pro Lauf werden höchstens zehn Organisationen bewertet. Für grössere Listen kannst du danach «Nur unbewertete Organisationen» wählen.

Fundspace sendet den aus dem Vereins-PDF ausgelesenen Text sowie Name, Rechtsform, Ort und Zweck der angezeigten Organisationen. Das PDF, private Notizen und Registerrohdaten bleiben lokal. Einzelheiten zu möglichen Aufbewahrungsfristen stehen in den [OpenAI-Datenkontrollen](https://developers.openai.com/api/docs/guides/your-data).
