# Fundspace für Windows

Fundspace hilft Vereinen, potenzielle Geldgeber im Schweizer Handelsregister zu finden. Du kannst die Ergebnisse direkt als Excel-Datei exportieren. Für eine freiwillige Bewertung stehen das lokale Ollama und die kostenpflichtige OpenAI API zur Wahl.

[Handbuch](docs/README.md) · [Historie](docs/Historie.md) · [Änderungsverlauf](CHANGELOG.md)

Die praktische Abnahme der React-Oberfläche und der Migration von `0.9.22-rc.2` wurde am 14. Dezember 2026 bestätigt. Der bisherige Streamlit-Rückweg wurde danach entfernt.

## Installation und sicherer Versionswechsel

1. Alle laufenden Recherchen pausieren und die KI-Bewertung beenden. Alle alten Fundspace-Instanzen vollständig schliessen (auch das Server-Konsolenfenster).
2. Bei einem Update den gesamten bisherigen lokalen Datenordner (siehe Tabelle unten) an einen geschützten lokalen Ort kopieren. Vorhandene Sicherungen nicht überschreiben. Das Zefix-Passwort liegt im System-Schlüsselbund; es ist nicht Bestandteil dieser Sicherung.
3. Das neue ZIP vollständig in einen neuen Ordner entpacken. Python 3.12 installieren, sofern noch nicht vorhanden. `Installieren.bat` ausführen. Die lokale `.venv` wird angelegt und die Abhängigkeiten installiert. Der Paketbezug kann eine Internetverbindung erfordern; dabei erfolgen keine Registerabfragen.
4. `Starten.bat` ausführen. Es aktiviert und prüft zuerst SQLite und startet anschliessend die lokale Webanwendung. Fundspace ist nur unter `http://127.0.0.1:8501` auf diesem Gerät erreichbar; öffne diese Adresse im Browser. Nur eine Programminstanz pro Datenordner verwenden. Bei vorhandenen Altdaten bestätige im Konsolenfenster mit `j`, dass alle alten Fundspace-Prozesse geschlossen sind. Fundspace sichert den Originalordner automatisch und aktiviert die Datenbank erst nach Prüfung. Keine Dateien aus dem alten Programmordner kopieren.
5. Version unten in der Seitenleiste oder bei schmalem Fenster am Seitenende kontrollieren. Bei einem Fehler alle Instanzen schliessen und den neueren Arbeitsstand separat sichern. Frühere Programmstände sind im lokalen Git-Verlauf verfügbar; ältere Versionen nicht gleichzeitig auf demselben Datenordner starten. Bei beschädigten Dateien keine leeren Ersatzdateien anlegen.

| Unterstütztes Betriebssystem | Installation | Start | Lokaler Datenordner | Passwortspeicher |
|---|---|---|---|---|
| Windows | `Installieren.bat` | `Starten.bat` | `%LOCALAPPDATA%\FundraisingFinderData` | Windows Credential Manager |

## Entwicklung

Automatisierte Tests: `python -m pytest -q -rs` im Projektordner (pytest separat erforderlich). Lokaler synthetischer Benchmark: `set PYTHONPATH=src` und `python scripts\qa_benchmark.py 100 1000 5000 10000`. Der Benchmark verwendet temporäre Testdaten und simulierte Modellantworten; keine Registerabfragen und kein echter Modellaufruf.

Die praktische Windows-Abnahme einschliesslich Migration wurde am 14. Dezember 2026 bestätigt. Die automatisierten Tests verwenden lokale Testdaten und simulierte Dienste; echte Modellinferenz und die tatsächliche Registerabdeckung wurden nicht geprüft. Produktivstart und Credential Manager sind ausschliesslich für Windows vorgesehen. Die Abhängigkeiten sind in Versionsbereichen definiert; reproduzierbare Windows-Installation und vollständige Sicherheitsprüfung externer Komponenten sind nicht nachgewiesen. Registerangaben ohne Gewähr und nicht rechtsverbindlich.
