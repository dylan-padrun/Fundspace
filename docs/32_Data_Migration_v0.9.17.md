# Fundspace v0.9.17 – Data Migration (Release Candidate)

## Freigabe und Umfang

Der Nutzer hat das Arbeitspaket v0.9.17 gemäss `31_SQLite_Foundation_v0.9.16.md` ausdrücklich freigegeben: vorhandene Daten sichern, migrieren und sämtliche aktiven Anwendungsdatenzugriffe auf SQLite umstellen. Kein neuer Funktionsumfang, keine Designänderung (ausser Versionsnummer), keine neuen Abhängigkeiten, keine echten Registerabfragen. v0.9.18 (Database Quality Assurance) ist noch nicht freigegeben.

## Sicherer Erststart auf Windows

1. Laufende Downloads pausieren und KI-Bewertungen beenden. **Alle älteren Fundspace-Prozesse einschliesslich Streamlit-Konsolenfenstern vollständig schliessen.** Alte Versionen kennen die neue Migrationssperre nicht; ein geschlossenes Browserfenster allein reicht nicht.
2. Als zusätzliche eigene Sicherung den bisherigen Ordner `%LOCALAPPDATA%\FundraisingFinderData` an einen geschützten lokalen Ort kopieren. Alte Sicherungen nicht überschreiben.
3. Das neue ZIP in einen neuen Programmordner entpacken, `Installieren.bat` wie bisher ausführen.
4. `Starten.bat` startet vor Streamlit das lokale Migrationsprogramm. Bei einem vorhandenen Altbestand ausdrücklich mit `j` bestätigen, dass alle alten Prozesse beendet sind. Bei Abbruch startet Streamlit nicht. Die Migration startet weder Registerrecherchen noch KI-Bewertungen. Bei einer Erstinstallation ohne Altbestand wird ein leerer, geprüfter Datenbankstand angelegt.
5. Das Programm sichert den vollständigen ursprünglichen Datenordner in `%LOCALAPPDATA%\FundraisingFinderData-backups\vor-sqlite-<UTC-Zeit>-<Kennung>`. Es prüft freien Speicherplatz, Dateizugriff, Kopie und Originalbestand anhand von SHA-256-Dateiprüfsummen und Dateigrössen. Die Sicherung bleibt lokal; sie kann private Daten enthalten. Keine Weitergabe in ZIP oder Git. Die Originaldateien werden nicht gelöscht, verändert oder in eine andere Struktur verschoben.
6. Erst nach dem erfolgreichen Import in eine separate Staging-Datenbank und der inhaltlichen Verifikation wird `fundspace.db` in `%LOCALAPPDATA%\FundraisingFinderData` aktiviert. Der Migrationsbericht befindet sich in der Tabelle `migration_info`; im Startfenster werden die Anzahl importierter Recherchen, Organisationen, Bewertungseinträge, der Sicherungspfad sowie Hinweise ausgegeben. Eine erneute Ausführung erkennt den bestätigten Stand, ohne erneut zu importieren.
7. Bestehende Recherchen, Vereinsprofile, Einstellungen und Excel-Export prüfen. Nicht erneut nach Registerdaten suchen. Bei einer fehlgeschlagenen Migration den Befund prüfen; alte Dateien und bereits erstellte Sicherungen bleiben erhalten. Keine leere Ersatzdatenbank anlegen und keine Schutzdateien entfernen.

Die Migration nutzt eine separate plattformabhängige Dateisperre gegen gleichzeitige neue Migrationsprozesse. Sie prüft den ursprünglichen Dateibestand nochmals unmittelbar vor der Aktivierung. Das Schliessen der alten Anwendung bleibt zwingend; die Sperre kann keine alte Anwendung am Schreiben hindern. Eine vollständige Windows-Prüfung steht aus. Ein Abbruch zwischen Aktivierung und Schreiben der Markierung ist durch den bestätigten Datenbankstatus beim nächsten Start erkennbar.

## Übernommene Daten und Verifikation

| Bereich | Behandlung |
|---|---|
| Rechercheparameter | Unverändert, einschliesslich früherer/zusätzlicher Parameter |
| Arbeitsstände | Replay von `state.json` und bestätigten `records.jsonl`-Ereignissen über den bisherigen Mechanismus; Reihenfolge, Status, Cursor, Pending, Outcomes, Zähler, Fehler und weitere Metadaten erhalten |
| Organisationen | Stabile Quellkennungen, manuelle Kennungen, getrennte Datenstände pro Recherche; keine Namensdeduplikation |
| Bewertungen | Aktuelle, fehlgeschlagene und historische Einträge einschliesslich früherer Scores, Modell, Digest, Regel-, Profil- und Datenversionen; keine Neuinterpretation oder Neubewertung |
| Vereinsprofile | Aktuelle gespeicherte Texte und Versionskennungen; unbekannte ältere Referenzen bleiben Referenzen ohne erfundenen Text |
| Vereins-PDFs | Unveränderte separate Dateien und vollständige Kopie in der Sicherung; aktuelle PDF-Datei bei vorhandenem SHA-256-Profilhash überprüfen; fehlende PDF-Datei als Hinweis, vorhandener Profiltext bleibt erhalten |
| Zefix | Benutzername, Kataloge, letzter Verbindungsstatus; Passwort bleibt im Windows Credential Manager, wird nicht ausgelesen oder in SQLite übertragen |
| Ollama | Modellname und Digest; keine Modellabfrage während der Migration |
| Register-Cache | Öffentliche Cache-Einträge und Abrufzeit erhalten; weiterhin 24-Stunden-TTL und ursprüngliche Identitäts-/Rechtsform-/Sitzprüfung |
| Anfragezustand | Gespeicherte Zeitpunkte und Serverfristen unverändert; falls alte globale Schutzdaten fehlen, alte auftragsbezogene Fristen wie bisher berücksichtigen |
| Recherche-Datierung | Erstellungs- und Änderungszeit aus den bisherigen Datei-Zeitstempeln für die unveränderte Sortierung/Bezeichnung |
| Nicht mehr verwendete Dateien | Frühere globale Abrufeinstellungen (seit v0.9.14 ohne aktive Funktion) und weitere nicht zugeordnete Dateien unverändert in Original und Backup; Hinweis/Dateiliste im lokalen Migrationsbericht |

Ein beschädigter vollständiger Journaleintrag, fehlendes erforderliches Journal, ungültige Einstellungen, unzulässige Cache-Daten oder ein abweichender PDF-Hash blockieren die Aktivierung. Eine unvollständige letzte Journalzeile wird als nicht bestätigter Rest behandelt; nur vollständig bestätigte Ereignisse werden importiert, die beschädigten Bytes bleiben im Original und Backup erhalten und der Warnhinweis bleibt am Rechercheauftrag sichtbar. Unbekannte optionale Recherchefelder bleiben als Nutzlast erhalten. Unbekannte aktive Einstellungen/abweichende Pflichtformate werden nicht stillschweigend verworfen; sie können eine manuelle Klärung erfordern. Nicht erkannte zusätzliche Dateien werden archiviert und gemeldet, nicht als neue aktive Datenfelder interpretiert.

Für alle importierten Recherchen erfolgt ein vollständiger Roundtrip-Vergleich der Parameter und des rekonstruierten Arbeitsstands einschliesslich Datensatzreihenfolge und Outcomes. Profile, Einstellungen, Cache, Anfragezustand, Anzahl und Identitäten der Recherchen werden überprüft. SQLite `integrity_check` und `foreign_key_check` müssen erfolgreich sein, bevor die Aktivierung erfolgt. Kein Dual-Write und kein automatischer Rückfall auf JSON.

## Datenmodell und aktiver Zugriff

Die isolierte Schema-Version 1 von v0.9.16 war noch nicht produktiv. Die aktive Schema-Version **2** ergänzt die in der Migration benötigten Recherche-Zeitstempel und die Tabelle `migration_info`. Die bestehenden zwölf Fachtabellen und die View `assessment_history` bleiben erhalten. Eine experimentell angelegte Schema-1-Datenbank oder eine fremde/neuere Datenbank wird nicht überschrieben; die unterstützte Migration erfolgt aus dem ursprünglichen JSON-/JSONL-Bestand.

`storage/core.py` ist die zentrale Kompatibilitätsschicht für die bestehenden UI-/Service-Aufrufer. Bisherige Pfadparameter dienen dort ausschliesslich als logische Kennungen. Die Rechercheauswahl liest die Aufträge und Zeitstempel aus SQL, nicht aus Verzeichnislisten. Alle aktiven Recherchen, Ergebnis-/Bewertungswrites, Einstellungen, Profiltexte, Cache und Anfragezustände verwenden SQLite. Originaldateien werden im Betrieb nicht gelesen oder beschrieben. `storage/legacy.py` ist nur lesend für die Migration. Die historischen Schreibpfad-Regressionstests verwenden getrennte Testfixtures, nicht einen produktiven JSON-Fallback.

Beim Abruf werden pro verarbeitetem Eintrag Organisationsdaten, Ergebnisstatus und Fortschritt gemeinsam in einer revisionierten Transaktion gespeichert. Die KI speichert je bearbeitetem Datensatz eine inkrementelle Transaktion. Stale-Writer-Prüfung verhindert, dass ein veralteter Arbeitsstand eine neuere Speicherung überschreibt. Unveränderte Organisationsdatensätze werden nicht erneut geschrieben. Die frühere `_seq` bleibt historische Metadaten; `_revision` ist die neue Laufzeit-Revisionskennung und wird nicht in die Originalnutzlast aufgenommen. `foreign_keys=ON`, `synchronous=FULL`, kurze Verbindungen, Standard-Rollback-Journal; keine neue Datenbankbibliothek. Historische JSON-Nutzlasten innerhalb SQLite sind keine zusätzlichen externen Arbeitsdateien. Die Excel-Spalten und KI-Regeln bleiben unverändert.

PDFs, Schriftdateien, OS-Dateisperre für Registeranfragen (`request.lock`), Migrationssperre und die Aktivierungsmarkierung `.sqlite-activated` bleiben bewusst separate Dateien. Die Markierung verhindert eine versehentliche Neumigration veralteter Originaldateien, falls die aktive Datenbank fehlt. Die Migrationssicherung enthält keine Kopie des Passworts aus dem Windows Credential Manager. Der Aufruf von Streamlit ohne den Launcher verlangt eine bereits bestätigte Datenbank und startet keine Migration selbständig.

## Rückkehr zur alten Version

Keine automatische Rückwärtsmigration. Alle Fundspace-Prozesse schliessen; den gesamten aktiven Ordner mit SQLite und PDFs separat an einen geschützten Ort kopieren. Für die Rückkehr zu v0.9.16 oder älter die vollständige Sicherung **vor SQLite** in einen konsistenten Datenordner zurückkopieren (vorher aktuellen Ordner sichern/umbenennen, nicht einzelne Dateien mischen). Dadurch sind nur die Daten bis zum Migrationszeitpunkt verfügbar. Neuere SQLite-Änderungen gehen nicht automatisch in den alten Arbeitsstand ein. Die ältere Programmversion nicht parallel mit der SQLite-Version auf demselben Ordner betreiben. Wiederherstellung aus einem aktuellen SQLite-Backup inklusive PDFs und umfassende Backup-API-Tests sind Teil des noch offenen Pakets v0.9.18.

## Qualitätssicherung

Ausgangsstand: 200 bestandene Offline-Tests, Streamlit-Modul übersprungen. Ergebnis v0.9.17: **223 bestandene Tests, 0 fehlgeschlagene**, acht Streamlit-Fälle im übersprungenen Modul. 23 neue Tests (einschliesslich parametrisierter Fehlerfälle). Die bisherigen funktionalen Tests verwenden den aktiven SQLite-Pfad; historische dateispezifische Tests verwenden explizite Testfixtures. Reale HTTP-Aufrufe sind in den Tests blockiert. Getestet: vollständige Sicherung und Replay inklusive Bewertungshistorie, Originaldateien unverändert, getrennte Recherchegrundlagen, Excel, Profile/Versionen, Modellwahl, Cache, Schutzfristen, fehlgeschlagene/abgebrochene Migration, Wiederholung, fehlende Datenbank, Fremd-/unbestätigte Datenbank, parallele Migrationssperre unter Linux, atomare inkrementelle Writes, Stale-Writer-Schutz, beschädigter/missing Anfragezustand, keine externen JSON-Schattenwrites.

Synthetischer Kurzbenchmark (`PYTHONPATH=src python scripts/qa_benchmark.py 100 1000`), Linux, keine echte Inferenz oder Registerabfrage:

| Organisationen | KI-Antworten simuliert und gespeichert | Excel-Export | Prozess-Peak-RSS |
|---:|---:|---:|---:|
| 100 | 0,257 s | 0,098 s | 112,3 MiB |
| 1’000 | 2,396 s | 0,854 s | 125,4 MiB |

Keine Geschwindigkeitsgarantie: SQLite hat Transaktions- und Verbindungsaufwand, diese Messung ist langsamer als der ältere synthetische JSONL-Benchmark bei 1’000 Einträgen. Vollständige 5’000-/10’000er-Belastungsprüfung, Backup-API und Restore, Unterbrechungstests auf OS-Ebene, Windows-Dateisperren und tatsächliche Browser-/Streamlit-Prüfung bleiben v0.9.18 bzw. der praktischen Abnahme vorbehalten. Keine echte Ollama-Inferenz; produktive Daten des Nutzers wurden hier weder geöffnet noch migriert. Keine echten Registerabfragen. Eine unbekannte Legacy-Struktur oder ein beschädigter realer Arbeitsbestand kann die Migration sicher blockieren und erfordert einen separat freizugebenden Korrekturschritt.
