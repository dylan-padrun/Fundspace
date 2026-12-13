# Fundspace für Windows

Fundspace hilft Vereinen, potenzielle Geldgeber im Schweizer Handelsregister zu finden. Du kannst die Ergebnisse direkt als Excel-Datei exportieren. Für eine freiwillige Bewertung stehen das lokale Ollama und die kostenpflichtige OpenAI API zur Wahl.

[Handbuch](docs/README.md) · [Historie](docs/Historie.md) · [Änderungsverlauf](CHANGELOG.md)

Der Windows-Start der React-Oberfläche ist bestätigt. Die vollständige praktische Abnahme von `0.9.22-rc.2` steht aus.

## Installation und sicherer Versionswechsel

1. Alle laufenden Recherchen pausieren und die KI-Bewertung beenden. Alle alten Fundspace-Instanzen vollständig schliessen (auch das Server-Konsolenfenster).
2. Bei einem Update den gesamten bisherigen lokalen Datenordner (siehe Tabelle unten) an einen geschützten lokalen Ort kopieren. Vorhandene Sicherungen nicht überschreiben. Das Zefix-Passwort liegt im System-Schlüsselbund; es ist nicht Bestandteil dieser Sicherung.
3. Das neue ZIP vollständig in einen neuen Ordner entpacken. Python 3.12 installieren, sofern noch nicht vorhanden. `Installieren.bat` ausführen. Die lokale `.venv` wird angelegt und die Abhängigkeiten installiert. Paket- und Schriftbezug können eine Internetverbindung erfordern; dabei erfolgen keine Registerabfragen.
4. `Starten.bat` ausführen. Es aktiviert und prüft zuerst SQLite und startet anschliessend die lokale Webanwendung. Fundspace ist nur unter `http://127.0.0.1:8501` auf diesem Gerät erreichbar; öffne diese Adresse im Browser. Nur eine Programminstanz pro Datenordner verwenden. Bei vorhandenen Altdaten bestätige im Konsolenfenster mit `j`, dass alle alten Fundspace-Prozesse geschlossen sind. Fundspace sichert den Originalordner automatisch und aktiviert die Datenbank erst nach Prüfung. Keine Dateien aus dem alten Programmordner kopieren.
5. Version in der Fussleiste kontrollieren. Bei einem Fehler alle Instanzen schliessen und den neueren Arbeitsstand separat sichern. Der vorherige Streamlit-Stand ist im lokalen Git-Verlauf verfügbar; nicht beide Programmversionen gleichzeitig auf demselben Datenordner starten. Bei beschädigten Dateien keine leeren Ersatzdateien anlegen.

| Unterstütztes Betriebssystem | Installation | Start | Lokaler Datenordner | Passwortspeicher |
|---|---|---|---|---|
| Windows | `Installieren.bat` | `Starten.bat` | `%LOCALAPPDATA%\FundraisingFinderData` | Windows Credential Manager |

## Entwicklung

Automatisierte Tests: `python -m pytest -q -rs` im Projektordner (pytest separat erforderlich). Lokaler synthetischer Benchmark: `set PYTHONPATH=src` und `python scripts\qa_benchmark.py 100 1000 5000 10000`. Der Benchmark verwendet temporäre Testdaten und simulierte Modellantworten; keine Registerabfragen und kein echter Modellaufruf.

Die Offline-Tests auf dem Linux-Entwicklungshost ersetzen keine praktische Windows-Installation, Browser-/Tastaturprüfung, echte Modellinferenz oder Prüfung der tatsächlichen Registerabdeckung. Produktiver Start und Credential Manager sind ausschliesslich unter Windows vorgesehen. Die Abhängigkeiten sind in Versionsbereichen definiert; reproduzierbare Windows-Installation und vollständige Sicherheitsprüfung externer Komponenten sind nicht nachgewiesen. Registerangaben ohne Gewähr und nicht rechtsverbindlich.
