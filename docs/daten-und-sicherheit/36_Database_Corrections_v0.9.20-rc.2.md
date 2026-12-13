# Fundspace v0.9.20-rc.2 – Database Corrections

## Freigabe und Umfang

Nutzerfreigabe: ausschliesslich QA-01 und QA-02 gemäss Datenbankprüfbericht v0.9.20 korrigieren und erneut testen. Ausgangspunkt Git-Commit `9f28693`, Tag `v0.9.20-rc.1`. Keine neuen Funktionen, Designänderungen, Registerabfragen, Bibliotheken oder Schemaänderungen. Keine realen Arbeitsdaten geöffnet, verändert oder migriert.

## QA-01 – Logische Datenintegrität

`SQLiteStore.integrity_check()` prüft weiterhin SQLite-Struktur (`PRAGMA integrity_check`) und Fremdschlüssel. Bei strukturell intaktem Bestand prüft es zusätzlich sämtliche zehn JSON-Nutzlastspalten in einer konsistenten Lesetransaktion:

| Tabelle | Spalte(n) |
|---|---|
| researches | parameters, state |
| research_results | evidence |
| research_progress | payload |
| assessments | payload (auch Historie und Fehler) |
| club_profile_versions | payload |
| settings | payload |
| register_cache | payload |
| request_state | payload |
| migration_info | payload |

JSON muss parsbar sein und die erwartete Grundform besitzen (Objekte, Benutzername als Zeichenkette, Profilkennung und Versionskennung passend zur Zeile, Profiltext und Name als Zeichenkette, Status als Zeichenkette sowie die grundlegenden Objektfelder für Fortschritt/Bewertungen). Nichtstandard-Konstanten NaN und Infinity werden abgelehnt. SQL-NULL für historische Profilreferenzen ohne verfügbaren Text bleibt zulässig, nicht aber für eine aktiv ausgewählte Profilversion. Historische Bewertungsformate und unbekannte zusätzliche Felder werden nicht nach heutigen Fachregeln umgeschrieben oder bewertet. Die Prüfung ist keine vollständige fachliche Validierung aller verschachtelten Felder und kein Schutz gegen jede denkbare, syntaktisch gültige Inhaltsmanipulation.

`integrity_check()` bewahrt die bisherige Rückgabeform; bei logischem Befund enthält die erste Liste anstelle von `ok` eine Meldung mit statischem Tabellennamen und Spalte, ohne private Nutzdaten oder Datensatzkennungen. Eine beschädigte JSON-Nutzlast beim direkten Lesen löst einen kontrollierten StorageError aus. `_verify_active()` verlangt die erweiterte Prüfung vor Bestätigung einer bereits aktiven Datenbank; damit gelten die Regeln beim Launcher, beim Wiederöffnen einer wiederhergestellten Datenbank, beim Aufruf der Streamlit-Anwendung und bei der bestehenden Altdatei-Bereinigung. Auch die Staging-Datenbank vor erstmaliger Aktivierung wird mit derselben Prüfmethode überprüft. Ein Fehler blockiert die Aktivierung/Verwendung und die Bereinigung. Keine Ersatzdatenbank, keine automatische Reparatur, keine Löschung beschädigter Einträge. Das bestehende Startfehler-UI bleibt unverändert.

Die Prüfung läuft bei jedem Aufruf von `_verify_active()`, somit auch bei den bestehenden Streamlit-Reruns. Bei einer Altdatei-Bereinigung mit vorhandenen Kandidaten bleibt die bisherige zusätzliche Integritätsprüfung vor Löschung bestehen. Es gibt keinen zusätzlichen Scan pro inkrementellem Schreibvorgang. Startkosten separat gemessen; keine Browser-Latenzgarantie.

## QA-02 – Historische Profiltexte schützen

`save_profile()` liest innerhalb derselben Schreibtransaktion die vorhandene Nutzlast der identischen Profil-/Versionskennung. Wenn ein bereits gespeicherter Text vom neuen Text abweicht, wird die Transaktion mit `ProfileVersionConflict` abgebrochen. Weder bestehende Nutzlast noch aktuelle Profilzuordnung noch Bewertungsreferenzen werden dabei geändert. In der vorhandenen Profil-Fehlermeldung wird der Konflikt verständlich erklärt. Das bestehende PDF-Hash-Verfahren bleibt unverändert. Ein neuer Text unter einer neuen Versionskennung bleibt möglich.

Technische Konkretisierung: Ein identischer Text darf wie bisher erneut gespeichert werden, auch mit anderem Vereinsnamen; der Name ist keine fachliche KI-Bewertungsgrundlage. Ein bisheriger SQL-NULL-Platzhalter darf mit dem tatsächlich bekannten Profil gefüllt werden. Es wurde kein neues Schema und keine neue Versionskonvention eingeführt. Der Schutz betrifft den fachlichen Text, nicht eine generelle Unveränderbarkeit sämtlicher Profilmetadaten. Bereits vor dem Update überschriebene historische Texte werden nicht rekonstruiert.

## Testergebnisse

Linux, Python 3.13.5, SQLite 3.46.1. `python -m pytest -q -rs` vor Änderung: 256 bestanden, 2 erwartete Fehler (QA-01/02), 1 übersprungenes Modul. Nach Korrektur: **281 bestanden, 0 fehlgeschlagen, 0 XFAIL, 1 übersprungenes Modul** (8 Streamlit-Fälle; Abhängigkeit nicht installiert). 23 zusätzliche parametrisierte Fälle, die zwei ursprünglichen XFAIL-Tests sind nun reguläre bestandene Tests. Ein zwischenzeitlicher Regressionstest für die alte Versionsnummer wurde auf rc.2 aktualisiert; abschliessender vollständiger Lauf 12,63 s.

Geprüft: ungültiges JSON und falsche Grundform in allen zehn Spalten, historische Bewertungen, falsche aktive Profil-NULL-Nutzlast, gültige historische Platzhalter, kontrollierter Startabbruch und direkte Lesefehler, unveränderte Datenbankdatei, logisch beschädigte wiederhergestellte Datenbank und blockierte Altdatei-Bereinigung, Ablehnung unterschiedlicher Texte für aktive und historische Versionen, Transaktionsrollback, Erhalt von Bewertungsreferenzen, zulässige Wiederholung/Namensänderung. Bestehende Last-, Migrations-, Absturz-, Backup- und Restore-Tests wurden erneut mit ausgeführt. Kein echter Stromausfall, keine tatsächliche Plattform-Desktop-Abnahme, keine Ollama-Inferenz. Echte HTTP-Aufrufe sind in den Offline-Tests gesperrt.

Zusätzliche Stichprobe: 10’000 synthetische Organisationen, 20’000 aktuelle/historische Bewertungseinträge in einer aktiven SQLite-Datenbank; fünf Aufrufe von `_verify_active()` im selben lokalen Linux-Prozess: 0,156 / 0,145 / 0,152 / 0,151 / 0,146 s; Median **0,151 s**. Enthält SQLite-Struktur-, Fremdschlüssel-, JSON- und Migrationsnachweisprüfung. Keine Browser- oder Windows-Messung, keine allgemeine Laufzeitgarantie. Keine Performance-Optimierung ausserhalb des freigegebenen Pakets.

## Versionswechsel und Grenzen

Alle Fundspace-Instanzen beenden, vollständigen privaten Datenordner separat sichern, ZIP in einen neuen Programmordner entpacken und bestehende plattformspezifische Installations-/Startanleitung befolgen. Schema bleibt Version 2. Bei intakter bereits aktivierter Datenbank keine erneute Migration. Bei Fehler Sicherung prüfen und keine ältere Version auf dem beschädigten Bestand betreiben. Keine produktive laufende Backup-Funktion ergänzt; die bestehende Migrationssicherung bleibt unverändert.

Die private Git-Historie bleibt privat; sie enthält ältere projektbezogene Textangaben. Keine Publikation, keine Historienumschreibung, keine Datenbankdatei im ZIP oder Git. Nur die freigegebenen Korrekturen, Tests, Fehlerhinweis und Release-Dokumentation. Produktivabnahme, Sicherheits-/Codeüberprüfung, Streamlit-Integrationstests und Plattformabnahme bleiben offen. Nächstes Arbeitspaket bedarf ausdrücklicher Freigabe.
