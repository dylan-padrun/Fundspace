# Fundspace v0.9.16 – SQLite Foundation

## Status und Freigabegrenze

Der Nutzer hat die SQLite-Umstellung vor v1.0 auf Basis der vorgeschlagenen Roadmap freigegeben. Dieses Paket schafft die technische Grundlage. Es **migriert keine bestehenden Arbeitsdaten und aktiviert SQLite nicht im laufenden Programm**. Das bisherige JSON-/JSONL-Format bleibt vollständig nutzbar. Die bisherige Entscheidung gegen SQLite in den historischen Konzeptdokumenten 05/06 wird schrittweise ersetzt; deren Anforderungen zu Datenidentität, Profiltrennung, Datenschutz und manuellen Starts bleiben massgebend.

## Technische Ausgangslage

v0.9.15 nutzt `storage/core.py`, `storage/journal.py`, `storage/register_cache.py`. Weitere direkte Dateizugriffe liegen insbesondere in `ui_wizard.py`, `ui_results.py`, `ui_assessment.py`, `ui_profiles.py`, `ui_export.py`, `ui_settings.py`, `ui_sidebar.py`, `services/importer.py`, `services/ai.py` und `services/request_control.py`. Die Umschaltung muss alle diese Zugriffe berücksichtigen. Eine blosse Ersetzung des Arbeitsjournals reicht nicht.

## Schema-Version 1

`src/fundspace/storage/sqlite_store.py` implementiert ein unabhängig testbares Repository mit Python-Standardbibliothek `sqlite3`. Keine neuen Paketabhängigkeiten. `SQLiteStore(path)` erzeugt keine Dateien; `initialize()` muss ausdrücklich aufgerufen werden. Der vorgesehene spätere Pfad ist `%LOCALAPPDATA%\FundraisingFinderData\fundspace.db`.

```mermaid
erDiagram
    organizations ||--o{ research_results : identifies
    researches ||--o{ research_results : contains
    researches ||--o{ research_outcomes : records
    organizations ||--o{ research_outcomes : identifies
    researches ||--o{ research_progress : tracks
    research_results ||--o{ assessments : has
    club_profiles ||--o{ club_profile_versions : versions
    club_profiles ||--o{ assessments : evaluates_for
    club_profile_versions o|--o{ assessments : basis
    ai_models o|--o{ assessments : model
    organizations ||--o| register_cache : caches
```

| Tabelle / View | Zweck |
|---|---|
| `organizations` | Stabile Quellkennung oder manuelle UUID. Keine Namens-Deduplikation, kein unbelegtes Zusammenführen von UID/EHRA-Aliasen. |
| `researches` | Auftrag, Parameter, Zustandsmetadaten und Revisionsnummer. |
| `research_results` | Recherchebezogener Organisationsstand, Reihenfolge, Name, Rechtsform, Ort, Originaldaten und Ergänzungen. |
| `research_outcomes` | Auch nicht gespeicherte/verarbeitete Einträge und deren Ergebnis. |
| `research_progress` | Fortschritt und Cursor je Gemeinde. |
| `club_profiles` | Profilidentität und Verweis auf aktuelle Version. |
| `club_profile_versions` | Bekannte Profilversionen; alte referenzierte Versionen ohne gespeicherten Text werden als unbekannt erfasst. Kein erdichteter Text. |
| `assessments` | Aktuelle Bewertung, technischer Fehler oder historischer Eintrag; je Recherche, Organisation, Profil und Version. |
| `assessment_history` (View) | Sicht auf die historischen Einträge der Bewertungstabelle, ohne redundante Kopie. |
| `ai_models` | Modellname und optionaler Digest, eindeutig auch bei fehlendem Digest. |
| `settings` | Freigegebene Einstellungen: Benutzername, amtliche Kataloge, Verbindungsstatus, Modellauswahl. Kein Passwortfeld. |
| `register_cache` | Nur öffentliche LINDAS-Felder mit Abrufzeit. Kein Bewertungs- oder Notizcache. |
| `request_state` | Persistierter Zustand des Schnittstellenschutzes, einschliesslich bereits bestehender serverseitiger Wartezeiten. |

### Bewusste technische Konkretisierungen

- Stabile Identität ist von der konkreten Registerauskunft getrennt. Der gleiche Registereintrag kann in zwei Recherchen unterschiedliche Zwecke und Bewertungen haben. Ein globales Überschreiben würde den Grundlagenhash und die historische Beurteilung verfälschen.
- Relationale Schlüssel und Indizes tragen die Identität und Beziehungen. Variable Nutzdaten (z. B. Originaldaten und frühere Bewertungsformate) werden verlustarm als JSON-Nutzlast **innerhalb** der Datenbank gespeichert. Keine externen JSON-Dateien als zweiter führender Datenstand nach der späteren Aktivierung. Das vermeidet eine riskante Feld-für-Feld-Umformung ohne vollständige Kenntnis aller Altversionen. Keine Änderung an der sichtbaren Excel-Struktur.
- Historie ist eine View auf dieselbe Bewertungstabelle. Der Typ `history` und die Reihenfolge unterscheiden historische von aktuellen und fehlgeschlagenen Bewertungen. Alte Scores werden beim späteren Import nicht in aktuelle qualitative Bewertungen umgedeutet.
- Profilreferenzen dürfen auf unbekannte Altversionen zeigen; solche Referenzen werden nicht als aktive Vereinsprofile angeboten. PDF-Dateien verbleiben separat. Der Zefix-Passwortzugriff bleibt unverändert im Windows Credential Manager.
- Jede Operation öffnet und schliesst eine eigene Verbindung. Fremdschlüssel und `synchronous=FULL` sind aktiv. SQLite-Standardjournal, kein erzwungener WAL-Wechsel; Journalmodus wird in der späteren QA geprüft. Keine Netzwerk- oder Datenbankaktivität bei Modulimport.
- `application_id` und `user_version` schützen vor unbekannten Datenbanken; ein fremdes/neueres Schema wird nicht überschrieben. Es gibt noch keine Schema-Updates über Version 1 hinaus.
- Transaktionen mit `BEGIN IMMEDIATE` verhindern nicht atomare Schreibfolgen. `replace_research` verwendet optimistische Revisionsprüfung. Lesende Snapshots sind konsistent. `integrity_check()` liefert Datenbank- und Fremdschlüsselprüfung.
- Die Snapshot-API in diesem Paket ist bewusst eine Referenz für Import und Roundtrip, **kein freigegebener produktiver Batch-Schreibpfad**. In v0.9.17 sind inkrementelle Ergebnis- und Bewertungstransaktionen erforderlich, damit die v0.9.13-Performanceverbesserung nicht verloren geht.
- Die Cache-API liefert Rohdaten; die bisherige TTL von 24 Stunden und Abgleich von Identität, Sitz und Rechtsform müssen beim Anschluss des aktiven Cache-Dienstes weiterhin erzwungen werden.

## Nächste Pakete (separate Freigabe)

### v0.9.17 – Data Migration

1. Bestand ausschliesslich lesend erfassen, Anwendung vorher schliessen bzw. alle Schreiber sperren. Originaldatenordner vollständig sichern; ausreichenden Speicherplatz und Berechtigungen prüfen.
2. `parameters.json`, `state.json` und `records.jsonl` je Recherche über den bestehenden Replay-Mechanismus rekonstruieren. Bestätigte Journalereignisse übernehmen, beschädigte oder unvollständige Daten ausdrücklich behandeln. Keine Änderungen an Originaldateien.
3. Profile, vorhandene PDFs und historische Referenzen, Einstellungen, Kataloge, Modellwahl, Cache und Anfragezustand prüfen. Unbekannte Felder bzw. abweichende Altformate melden und nicht stillschweigend verwerfen. PDF-Dateien unverändert belassen; Passwörter nicht auslesen oder migrieren.
4. In separate Staging-Datenbank importieren. Inhaltliche Roundtrip-Prüfungen für Parameter, Datensätze, Progress, Outcomes, Historie, Grundlage/Modell, Cache und Einstellungen; `integrity_check`, `foreign_key_check` und Abgleich von Zählwerten. Fehler blockiert Aktivierung. Wiederholung darf keine Duplikate anlegen.
5. Aktive Datenzugriffe über Repository leiten (inkl. Auflistung, Sortierung, Metadaten, inkrementelle Ergebnis- und Bewertungswrites, Cache, Einstellungen). Kein Dual-Write, keine automatischen Registerabrufe oder KI-Neubewertungen.
6. Datenbank erst nach erfolgreichem Import und Verifikation aktivieren. Vorherige Dateien und Sicherung unverändert behalten. Rückkehr zu alter Programmversion nur mit konsistentem alten Datenstand; neue SQLite-Änderungen nicht automatisch rückwärts migriert. Explizites Verfahren dokumentieren.

### v0.9.18 – Database Quality Assurance

Transaktionen bei Unterbruch und Konkurrenz, Wiederholung der Migration, defekte DB/Dateien, Fremdschlüssel, Profile und Bewertungsbasis, Verlustfreiheit, Lasttests 100/1’000/5’000/10’000, SQLite-Backup-API und Wiederherstellung inklusive PDF-Dateien, Rechte und Windows-Dateisperren, Schutz vor unbeabsichtigten Registerabfragen. Danach Windows- und Browserabnahme; finale Version 1.0 erst nach ausdrücklicher Freigabe.

## Tests dieses Pakets

Ausgangsstand v0.9.15: 185 bestandene Offline-Tests. 15 neue Fälle testen Initialisierung, unbekannte/neue Schemata, Roundtrip, Deduplikation, getrennte Recherchegrundlagen, Revisionen, Rollback, Fremdschlüssel, Modell-/Profilversionen, Einstellungen ohne Passwortfelder, Cache-Trennung, Anfragezustand und unveränderte Legacy-Dateien. Die Tests verwenden ausschliesslich temporäre künstliche Daten. Keine produktiven Datenbanken angelegt, keine Migration ausgeführt, keine echten Register- oder Ollama-Aufrufe. Streamlit/Windows/Browser und die komplette Migration bleiben offen.

Gesamter Testlauf: `python -m pytest -q -rs`: **200 bestanden, ein Streamlit-Modul (8 Fälle) übersprungen**. Python-Standardbibliothek mit SQLite 3.46.1 in der Linux-Testumgebung.
