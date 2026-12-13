# Fundspace v0.9.20 – Datenbankprüfbericht

Prüfstand: 6. Dezember 2026 · Ausgangscommit `6cead97737c461ce8c3bf40f7bee8240d6f2cd3d` (v0.9.19-rc.1).

## Umfang und Ergebnis

Freigegeben: ausschliesslich synthetische Daten, Datenbank-QA, keine neuen Funktionen, keine Designänderungen, keine Registerabfragen, keine Fehlerbehebung ohne separate Freigabe. Produktivcode unverändert ausser Versionskonstante; Tests und Dokumentation ergänzt. Kein Schemawechsel, keine Bibliotheksinstallation, keine Veränderung persönlicher Arbeitsdaten. Alle Datenbank-/Backup-Dateien der Prüfung in temporären Testverzeichnissen. HTTP in der Testsuite und im Benchmark blockiert, KI-Antworten simuliert. Keine unabhängige Sicherheitsprüfung.

**Ergebnis: Prüfung durchgeführt, keine Produktivfreigabe.** Ausgangsstand 247 bestanden, 1 übersprungenes Modul. Abschluss 256 bestanden, 2 erwartete Fehler (strict XFAIL), 1 übersprungenes Modul (8 Streamlit-Fälle). Die 11 neuen Testfälle umfassen 9 bestandene und 2 reproduzierte negative Befunde. Mit `--runxfail` wurden beide erwarteten Fehler ausdrücklich nochmals ausgeführt: 2 fehlgeschlagen an den erwarteten Assertions. Sie sind nicht behoben und zählen nicht als bestandene Tests.

## Umgebung und Reproduzierbarkeit

Linux x86_64, Python 3.13.5, SQLite 3.46.1. Lokaler Container; keine Vergleichbarkeit mit einem konkreten Windows-PC ohne dortige Messung. Kein Streamlit installiert, keine OS-Schlüsselbundprüfung, keine echte Inferenz. Befehle aus dem Softwareverzeichnis:

```sh
python -m pytest -q -rs
python -m pytest -q -s tests/test_database_qa.py
python -m pytest -q --runxfail tests/test_database_qa.py -k 'logical_payload or profile_version_immutable'
PYTHONPATH=src python scripts/qa_benchmark.py 100 1000 5000 10000
```

Der letzte Befehl nutzt POSIX-Syntax; unter Windows vorab `set PYTHONPATH=src` in CMD. `--runxfail` muss bis zur genehmigten Fehlerbehebung zwei Fehlschläge anzeigen. `strict=True` macht ein unerwartetes Bestehen sichtbar.

## 1. Synthetische Anwendungsbelastung

Bestehender Benchmark, unveränderter Code: vollständige Recherchebestände speichern, laden, simulierte KI-Antwort pro Datensatz durch echte Geschäftslogik und SQLite-Inkrement speichern, erneut laden, Ergebniszeilen/Kategorien erzeugen und in Python nach Namen filtern, XLSX erzeugen und öffnen. Prüft Anzahl, sechs Nutzspalten, Bewertungsblatt und Kategorieergebnisse. Ein Lauf je Grösse, sequenziell im selben Prozess, keine statistische Streuung. Die initiale Snapshot-Schreibzeit ist in diesem Benchmark nicht separat gemessen. RAM ist kumulierter Peak des gesamten Prozesses inklusive Python und Excel, nicht allein SQLite. Die Werte enthalten keine Modellinferenz, Register-Latenz, Browserdarstellung oder Nutzerinteraktion.

| Organisationen | Laden unbewertet (s) | KI-Verarbeitung/Speicherung (s) | Laden bewertet (s) | Tabelle/Kategorien/Filter (s) | Excel (s) | XLSX (KiB) | Peak-RSS (MiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0.001 | 0.263 | 0.002 | 0.061 | 0.099 | 23 | 113.1 |
| 1000 | 0.004 | 2.332 | 0.009 | 0.543 | 0.883 | 143 | 126.0 |
| 5000 | 0.018 | 11.350 | 0.054 | 2.472 | 4.170 | 676 | 175.6 |
| 10000 | 0.035 | 21.640 | 0.230 | 5.355 | 8.601 | 1342 | 239.6 |

Bewertung: keine auffällige superlineare Skalierung im getesteten Bereich der Batchverarbeitung. Tabellenaufbereitung und Excel sind merkliche zusätzliche Kosten, kein genehmigter Optimierungsbedarf. Keine Latenzgarantie, keine Messung des echten UI. Kein umfangreicher paralleler Mehrbenutzertest (Einzelplatzanwendung).

## 2. Migration, Sicherung und Wiederherstellung

Separater Test `test_bulk_snapshot_migration_and_restore`, je Grösse ein Legacy-JSON-Arbeitsstand mit zwei Bewertungen pro Organisation (eine aktuelle, eine historische), Profil, synthetischem PDF-Bytefixture, Benutzernamen und Recherchefortschritt. Misst vollständige Migration inklusive Backup/Verifikation, anschliessend SQLite Backup API (`Connection.backup`, 64 Seiten je Schritt). Prüft Roundtrip aller Datensätze, vollständigen SHA-256-Dateimanifestvergleich des Originalbackups, zweimalige Altdatei-Bereinigung, unverändertes Dossier, SQL-Dump-Vergleich aller Tabellen, SQLite-Integritätsprüfung, erneutes Öffnen per Migrationsroutine und idempotente Bereinigung des wiederhergestellten Standes in separatem Datenverzeichnis. PDF-Fixture testet Dateierhaltung, nicht PDF-Parser. Die Backup-Messzeit umfasst nur die DB-Kopie, nicht PDF-Kopie oder Prüfung. Die gemessene Datenbankgrösse bezieht sich auf diesen anderen Datensatz, nicht den Anwendungsbenchmark. Werte aus dem ersten neuen Testlauf.

| Organisationen | Migration (s) | Backup API (s) | Datenbank (Bytes) | Datenbank (MiB) |
|---:|---:|---:|---:|---:|
| 100 | 0.026 | 0.002 | 192512 | 0.18 |
| 1000 | 0.084 | 0.003 | 798720 | 0.76 |
| 5000 | 0.388 | 0.006 | 3432448 | 3.27 |
| 10000 | 0.815 | 0.012 | 6721536 | 6.41 |

Weitere Tests bestanden: Backup während einer offenen, noch nicht bestätigten Schreibtransaktion enthält nur bestätigten Stand; beschädigte Backup-Kopie wird beim Öffnen erkannt; Originaldatenbank bleibt intakt. Prozessabbruch über `os._exit(77)` vor Commit (Rollback, Revision und Datensatz unverändert) und nach Commit (Daten und Revision erhalten); echter separater Linux-Prozess, kein simulierter Stromausfall. Bestehende Regressionstests prüfen zusätzlich inkrementelle Anwendungstransaktionen, stale writer, Migrationsjournal, Wiederholung, beschädigte Legacy-Daten, Cache, Profil-/Bewertungshistorie und Fremdschlüssel. 

**Backup-Grenze:** Die produktive App besitzt weiterhin nur die Sicherung vor der Migration, keine implementierte laufende SQLite-Backup-/Restore-Funktion. Geprüft wurde die Standard-API im isolierten Test, nicht eine solche Produktfunktion. Für einen manuellen vollständigen konsistenten Backup/Restore alle Fundspace-Instanzen beenden; aktuelle SQLite-Datei und externe Profil-PDFs bzw. ganzen lokalen Datenordner einschliesslich Aktivierungsmarker separat sichern, nicht in Git. Bei Wiederherstellung den aktuellen Ordner vorher sichern und keine Alt-/Neubestände mischen. OS-Schlüsselbund bleibt separat. Das pre-migration Backup bildet nur den früheren Zeitpunkt ab. Die manuelle Prüfung unter Windows/macOS/Linux-Desktop bleibt offen; Backup auf einem laufenden fremden System, echte Dateisystem-/Stromausfälle und vollständige plattformübergreifende Restore-Prozedur wurden nicht geprüft. Keine neue Backup-Funktion ohne Freigabe.

## 3. SQL-Abfragepläne und Git

`EXPLAIN QUERY PLAN` zeigt bei 1000 Datensätzen:

- Einzelresultat per Recherche-ID und Record-Key: `SEARCH research_results USING INDEX sqlite_autoindex_research_results_1 (research_id=? AND record_key=?)`.
- Ergebnisliste nach Position: `SEARCH research_results USING INDEX sqlite_autoindex_research_results_2 (research_id=?)`.
- Bewertungen nach Record-Key, Profil, Art und Ordinal: `SEARCH assessments USING INDEX sqlite_autoindex_assessments_1 (research_id=?)`.

Dubletten-Constraint geprüft; Fremdschlüssel- und Strukturprüfung erfolgreich bei gültigen Beständen. Diese drei Kernabfragen nutzen vorhandene Indizes, nicht alle SQL-Abfragen wurden profilometrisch analysiert. Die UI-Filterung läuft weiterhin in Python auf dem geladenen Bestand; kein SQL-Filterumbau vorgenommen. 

`git ls-files` und historische Pfadlisten `git log --all --format= --name-only` auf typische private Datenformate (DB/SQLite, JSON/JSONL, Excel/CSV, PDF/DOCX, PEM/KEY) geprüft: keine entsprechenden versionierten Pfade. `git check-ignore --no-index` bestätigt Ausschluss repräsentativer DB-/WAL-/SHM-, JSON-, Excel-, PDF- und Backup-Pfade. Keine Prüfung aller historischen Textinhalte auf Geheimnisse. Frühere bekannte Hinweise auf projektbezogene Angaben in Historie gelten weiter; kein öffentliches Git-Paket, kein Push. `.gitignore` ist kein Schutz vor erzwungenem Add. Keine Originaldaten geöffnet.

## 4. Offene Befunde zur ausdrücklichen Freigabe

### QA-01 – logische Beschädigung von JSON-Nutzlasten bleibt unentdeckt (hoch für Wiederherstellungs-/Integritätsprüfung)

Reproduktion: Synthetische Datenbank mit Recherche erstellen, per Test-SQL `research_results.evidence` auf ungültiges JSON setzen. `SQLiteStore.integrity_check()` gibt trotzdem `(['ok'], [])` zurück, da SQLite nur strukturelle Integrität und FK prüft. Die Migrationsroutine akzeptiert beim Neustart das vorhandene verifizierte `migration_info`; `read_research` scheitert anschliessend mit `JSONDecodeError`. Kein Hinweis, dass normale Schreibvorgänge ungültiges JSON erzeugen (Serializer erzeugt gültige Daten); gezielte Testmutation modelliert logische Beschädigung, keine Behauptung realen Datenverlusts. Auch ein structurally valid Backup kann dadurch fachlich beschädigt sein. Reproduktion: `test_logical_payload_corruption_detected_on_start`.

Vorschlag (nicht implementiert): an geeigneten Stellen der Aktivierung/Restore-Prüfung semantische Payload-Validierung ergänzen, mit kontrollierter Fehlermeldung, ohne automatische Reparatur, Löschung oder Ersatzdatenbank. Umfang, Startkosten und Verhalten bei historischen Daten separat freigeben. 

### QA-02 – vorhandene Profilversion kann überschrieben werden (mittel, Historisierung)

Reproduktion: `save_profile` mit identischer ID und Versionskennung, aber geändertem Text; die ursprüngliche Nutzlast wird durch `UPDATE club_profile_versions SET payload=...` überschrieben. Referenzen bestehender Bewertungen auf dieselbe Version bleiben unverändert. In der UI ist der Versionswert der PDF-SHA-256-Hash; ein gleiches PDF führt normalerweise zu identischem Text. Abweichender Text bei gleicher Kennung ist z. B. bei geänderter PDF-Extraktion denkbar; eine andere Benennung allein muss nicht zwingend fachlich eine neue Version bilden. Keine tatsächliche Nutzerhistorie betroffen oder untersucht. Reproduktion: `test_profile_version_immutable`.

Vorschlag (nicht implementiert): bei gleichem Schlüssel divergierenden fachlichen Profiltext nicht stillschweigend überschreiben; entweder kontrolliert ablehnen oder nach ausdrücklicher Freigabe separate Versionierungskonvention definieren. Namensänderungen und Historisierung separat klären. 

## 5. Freigabestatus

QA-Paket technisch abgeschlossen, beide Befunde offen und nicht repariert. Nur Versionsanzeige 0.9.20, neue Tests und Dokumentation; Funktionslogik, UI-Design, Schema, Abhängigkeiten unverändert. Keine reale Migration, keine Live-Schnittstellenaufrufe, keine produktive Datenbereinigung. Acht Streamlit-Fälle, echte Plattformabnahme, fachliche KI-Validierung, unabhängige Code-/Sicherheitsprüfung weiterhin offen. Kein neuer Entwicklungsschritt ohne Freigabe. Git-Tag nur RC; finale Produktivfreigabe durch Nutzer ausstehend.
