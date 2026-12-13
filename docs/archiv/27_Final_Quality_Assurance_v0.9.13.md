# Fundspace v0.9.13 – Final Quality Assurance (Release Candidate)

## Auftrag und Prüfgrenzen
Basis: v0.9.12-rc.1 (1188634), aus vorhandenem Git-Bundle geklont. Genehmigter Umfang: technische Qualitätsprüfung, nachgewiesene Fehler korrigieren, lokale Lasttests, Dokumentation. Keine neuen Anwendungsfunktionen, keine zusätzlichen echten Registerabfragen, keine Änderung am freigegebenen Design oder qualitativen Regelwerk. Die ältere Konzeptdokumentation ist historisch; aktuelle Regeln siehe README und AGENTS.md.

## Befunde und Änderungen

| Befund | Massnahme | Nachweis |
|---|---|---|
| KI-Batch lud und verglich das komplette Journal bei jedem einzelnen Ergebnis erneut (quadratischer Aufwand). | Vollständiges Replay zu Beginn, dann unter Prozess-Lock je betroffenem Datensatz genau ein durabler Update-Eintrag, Prüfung der letzten Sequenz, anschliessend Checkpoint. Bestehendes JSONL-Format bleibt. | Benchmark und Tests zu Replay, veraltetem Stand, Teilzeile und Checkpoint-Fehler. |
| Alte manuelle Listen ohne Journal wurden bei jeder Bewertung komplett neu geschrieben. | Vor dem Batch aus unverändertem gespeicherten Snapshot ein Baseline-Journal anlegen; bestehende Einträge erhalten. | Migrationstest. Vor Update sichern; alte Versionen können migrierte Listen nicht vollständig lesen. |
| Fehlt ein Journal nach dem Einlesen, konnte der allgemeine Persistenzpfad einen Stand mit Sequenz als Legacy-Liste überschreiben. | Fehlendes Journal bei vorhandener Sequenz ablehnen. Ungültige Status-, Sequenz-, Record- und Outcome-Strukturen nicht stillschweigend als leer behandeln. | Regressionstests. |
| Excel fragte für jede Zeile `max_row` ab und durchsuchte erneut alle Zellen. | Expliziter Zeilenzähler je Blatt, gleiche Nutzspalten, Texttyp und XML-Bereinigung beibehalten. | XLSX-Rücklesen, Formeltest, Benchmark. |
| Beschädigte lokale Parameter oder Bewertungsdaten konnten ungefiltert bis in die Streamlit-Darstellung gelangen. | Kontrollierte, neutrale Fehlermeldungen an relevanten Grenzen und im Seiten-/Footer-Aufruf, kein automatischer Reparaturversuch. | Codeprüfung; tatsächliche Streamlit-Ausführung noch offen. |
| Direkter Streamlit-Aufruf ausserhalb der BAT-Startdatei war nicht durch die Projektkonfiguration auf Loopback begrenzt. | Auch in .streamlit/config.toml Serveradresse 127.0.0.1 und Telemetrie aus. BAT-Start unverändert. | TOML-Test und bestehende Startskript-Tests. |
| README enthielt alte widersprüchliche Anweisungen zu Vorauswahl, UI, Modell und Tag. | Aktuelles Benutzer-/Installations-/Update-Handbuch, Index, Abnahme und Roadmap. Historische Release-Dokumente erhalten. | Abgleich mit v0.9.10–12, aktuellem Code und Freigaben. |

Das schnelle Journalverfahren schützt gegen veraltete Sequenzen im unterstützten Einzelinstanzbetrieb. Es ist keine Mehrprozess-Datenbank, kein Nachweis gegen externe Manipulation des Journals während des Laufs und keine Garantie gegen Stromausfall oder Dateisystemdefekte. Bei beschädigten Dateien auf Sicherung zurückgreifen. Für eine Migration alter manueller Listen ist ein vollständiges Backup besonders wichtig.

## Ausgeführte Tests
- v0.9.12: 168 bestanden, 1 Modul übersprungen.
- v0.9.13: 180 bestanden, 1 Modul übersprungen (8 Streamlit-Testfälle, Streamlit nicht installiert). 12 neue Testfälle. Bisherige Tests zu Registerzuordnung, Fehlern und Schnittstellenschutz, Profile/Modell, UI-Vertragsregeln, Excel und Integration erneut ausgeführt.
- Linux / Python 3.13.5, requests 2.32.5, openpyxl 3.1.5, pypdf 5.9.0, pytest 9.0.2. Windows Credential Manager/keyring und Streamlit nicht verfügbar. BAT-Dateien und Konfiguration statisch geprüft; keine Installation durchgeführt. Keine neuen Paketabhängigkeiten. Kein externer CVE-Abgleich; Versionsbereiche bleiben offen, kein reproduzierbarer Windows-Lockfile-Nachweis.
- Tests blockieren echte HTTP-Übertragungen über requests.Session.send. Benchmark sperrt HTTP und ersetzt die Ollama-Antwort. Keine echten LINDAS-, Zefix- oder Ollama-Anfragen. Keine produktiven Arbeitsdaten verwendet. Die Historie wird separat als vollständiges Bundle gesichert.

## Lokaler Belastungstest
Reproduzierbares Skript `scripts/qa_benchmark.py`. Temporärer Datenordner, synthetische Organisationen, ein künstliches Profil, dieselbe vorgegebene gültige Modellantwort, pro Ergebnis fsync/Checkpoint. Gemessene Zeiten einer Linux-Ausführung mit dem abschliessenden v0.9.13-Code. Gerundet; keine Windows- oder Inferenzzeitprognose. Peak-RSS ist kumulierter Prozesshöchstwert inklusive Bibliotheken, kein isolierter Verbrauch der Liste. XLSX erneut geöffnet und Zeilen-/Spaltenzahl, Statuszahlen und erhaltene Datensätze kontrolliert.

| Anzahl | Laden | Batch (simuliert) | Replay nach Batch | Zeilen/Status/Suche | Excel | Peak-RSS MiB |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | <0,01 s | 0,118 s | 0,002 s | 0,004 s | 0,047 s | 111 |
| 1’000 | 0,003 s | 1,024 s | 0,017 s | 0,043 s | 0,366 s | 122 |
| 5’000 | 0,019 s | 5,300 s | 0,084 s | 0,221 s | 1,793 s | 173 |
| 10’000 | 0,018 s | 10,444 s | 0,116 s | 0,431 s | 3,671 s | 233 |

Vergleich Ausgangsversion (gleicher synthetischer Benchmark): 1’000 Batch 11,911 s, Excel 1,035 s. Nach Korrekturen 1,024 s bzw. 0,366 s. Bei 5’000 dauerte Excel nach nur der Journaloptimierung 16,501 s; der anschliessende 10’000er-Lauf überschritt die damalige Tool-Zeitgrenze. Nach der Excel-Korrektur wurden alle vier Grössen erfolgreich abgeschlossen. Kein Benchmark der Browser-Renderingzeit, des Windows-Dateisystems, des tatsächlichen Ollama-Modells oder der Registerdienste.

## Fachliche Referenzprüfung
Der Katalog enthält 80 eindeutige Fälle mit gültigen Kategorien. 10 deterministische Fälle (R61–R68, R70, R71) wurden ohne Modell mit der vorhandenen Ausschluss-/Fehlzwecklogik geprüft; 10/10 entsprechen den Sollkategorien. Die übrigen 70 erfordern echte Modellinferenz. Die simulierte Antwort im Lasttest ist kein fachlicher Test. Sollwerte sind Entwurf; keine freigegebene pauschale Genauigkeitsschwelle. Bei der Abnahme besonders auf unberechtigte Ausschlüsse, Zweckbindungen, vollständigen Zweck, keine regionale Bewertung und erfundene Förderzusagen achten. Regelversion `fundraising-qualitative-v2` und Prompt unverändert.

## Auditübersicht

| Bereich | Ergebnis / offene Grenze |
|---|---|
| Architektur | Klare vorhandene Trennung UI / Dienste / Speicher / Design, keine neuen Laufzeitmodule oder Abhängigkeiten; keine unnötige Umstrukturierung. Historische Regeln verbleiben dokumentiert. |
| Datenintegrität | Bestehende und neue Journal-/Abbruch-/Historien-/Migrations-Tests bestanden. Kein echter Stromausfall oder Mehrprozess-Schreibtest. |
| Datenschutz | Quellcode: Registerzugänge Windows Credential Manager; lokale KI ohne Proxy/Redirects; kein automatischer Fallback. Lokale Ollama-Installation selbst nicht netzwerkisoliert nachgewiesen. |
| Register | HTTP-Adapter laufen über zentrale Steuerung; bisherige Tests zu Wartezeit, 429/503, Retry-After, Sperren und manuellem Resume bestanden. Keine echte Verifikation der Anbieterlimiten oder Abdeckung. |
| UI | Design-, Navigations-, Kontrastpaar- und Layout-Vertragstests bestanden; keine neue Gestaltung. Tatsächliche Darstellung, Tastatur und Browser-Performance offen. |
| KI | Modellwechsel/Historie/Format/Fehlerbehandlung in Offline-Tests; 10 deterministische Referenzfälle. 70 Modellreferenzen und Kompatibilität unter realem Ollama offen. |
| Excel | Vollständigkeit der sechs Nutzspalten, Teilbestand, Textschutz, Modellbezug, 10’000 synthetische Zeilen geprüft; tatsächliches Öffnen in Windows Excel separat. |
| Installation | Startskript, lokale Pfade und Konfiguration statisch geprüft. Windows, Abhängigkeitsinstallation, Fontdownload und Credential Manager nicht praktisch geprüft. |
| Git | Vollständige Historie beibehalten; keine privaten Arbeitsdateien in Release. Statische Pfad-/Secret-Mustersuche ist kein vollständiges Sicherheitsaudit. |

## Freigabe
RC, keine Produktivfreigabe. Praktische Abnahme siehe [28_Produktivabnahme_Roadmap.md](../28_Produktivabnahme_Roadmap.md). Kein endgültiger Tag v1.0 ohne ausdrückliche Freigabe nach Abschluss der erforderlichen Prüfungen bzw. dokumentierter Risikoakzeptanz.
