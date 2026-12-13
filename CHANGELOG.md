# Fundspace – Änderungsverlauf

[Handbuch](docs/README.md) · [Meilensteine](docs/Historie.md) · [Entwicklungsregeln](AGENTS.md)

## Unveröffentlicht

### Anwendung

- `Starten.bat` startet unter Windows die React-Oberfläche mit FastAPI auf `127.0.0.1:8501`. Streamlit bleibt bis zur Abnahme als Rückweg erhalten. Die Startskripte und Passwortspeicher für macOS und Linux entfallen. Der Windows-Datenordner und bestehende Zugangsdaten bleiben kompatibel.
- «Meine Recherchen» ist der Einstieg. Gespeicherte Listen lassen sich durchsuchen und nach Status filtern. Die Detailansicht zeigt Fortschritt und Ergebnisse in Seiten zu 50 Einträgen. Nach einem Neustart lässt sich die Recherche manuell fortsetzen.
- Im Assistenten sind Gemeinden und Rechtsformen durchsuchbar. Filtern erhält die Auswahl und löst keinen Registerabruf aus.
- Beim Wechsel zwischen Anlegen und Bearbeiten eines Vereinsprofils setzt sich das Formular zurück. KI-Auswahl, Fortschritt, Ergebnisse und Excel-Export stehen auf einer Seite.
- Neben Ollama ist OpenAI optional verfügbar. Vor dem Start erscheinen Umfang, Datenübermittlung, Kostenhinweis und der Hinweis auf sensible Daten. Der PDF-Text bleibt ausgeblendet. Pro bestätigtem Lauf sind höchstens zehn OpenAI-Anfragen möglich.

### Prüfstand

Der Nutzer hat den Windows-Start bestätigt. Beim Wechsel auf Windows als einzige Laufzeitplattform bestanden 384 Python-Tests. TypeScript-Prüfung und Vite-Build waren im Zuge der Umstellung erfolgreich. Die technischen Stände sind unter `99188a6`, `5dc3c59`, `33ad31a` und `a77b799` verfügbar.

Die vollständige praktische Abnahme steht aus. Offen sind insbesondere die Nutzerwege einschliesslich Excel, Browserbedienung mit Tastatur und Zoom, Credential Manager, Update und Rückkehr mit einer Datenkopie sowie echte Register- und Modellprüfungen. Der Browserstart auf dem Linux-Testhost scheiterte an der fehlenden Bibliothek `libnspr4.so`.

### Dokumentation

- Das Handbuch und die kurze Historie bilden die Dokumentation der aktuellen Anwendung. Die drei unveränderten KI-Referenzdateien liegen unter `tests/fixtures/assessment/`. Die Pfade im Prüfskript und im zugehörigen Test wurden angepasst.
- Die Entwicklungsregeln sind nach Aufgaben gegliedert. Frühere Zwischenstände und ausführliche Prüfprotokolle bleiben im lokalen Git-Verlauf verfügbar.

## Frühere technische Stände

| Stand | Wesentliche Änderung |
|---|---|
| v0.9.22-rc.2 | Drei qualitative Kategorien und eine konkrete Prüfhandlung bei Abklärungsbedarf. Frühere Bewertungen bleiben erhalten. Fachliche Modellabnahme offen. |
| v0.9.21-rc.2 | Prüfungen der Modellidentität, Profiländerungen und Recherchefortschritte korrigiert. Die Sicherheitsabnahme der Abhängigkeiten (SEC-01) blieb offen. |
| v0.9.20-rc.2 | Datenbankprüfung auf gespeicherte JSON-Inhalte erweitert und Profilversionen gegen Überschreiben geschützt. |
| v0.9.17 bis v0.9.17-rc.2 | SQLite nach geprüfter Sicherung aktiviert. Unveränderte, erfolgreich übernommene Altdateien werden nach Prüfung aus dem aktiven Ordner entfernt. |
| v0.9.8 bis v0.9.15 | Registerzugriffe serialisiert, Abrufabstände je Recherche und lokale Modellauswahl eingeführt. |
| v0.8.0 bis v0.9.7 | Regionale Registerrecherche auf LINDAS ausgerichtet und profilbezogene Bewertungen vom Registerexport getrennt. |
| v0.7.9 | Letzte dokumentierte finale Benutzerabnahme am 28. November 2026. |

## Vollständige frühere Einträge

`git show 216553a:CHANGELOG.md` zeigt alle Einträge vor der Konsolidierung. Die darin genannten nummerierten Unterlagen sind mit ihren damaligen Pfaden im Git-Stand `b8ea804` erhalten.
