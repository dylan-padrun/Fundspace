# Changelog

Frühere nummerierte Dokumente sind mit ihren damaligen Pfaden im Git-Stand `b8ea804` erhalten. Siehe [Historie](docs/Historie.md).

## Unveröffentlicht – Arbeitspaket 44, Phase D: React/FastAPI-Umstellung
- Windows ist das einzige unterstützte Produktbetriebssystem. Unix-Installations- und Startskripte sowie macOS-/Linux-Credential-Manager-Backends entfernt. Windows-Datenpfad und Credential-Manager-Dienst bleiben gleich; App-Start und API-Lebenszyklus verweigern andere Betriebssysteme. Linux-Datenpfad bleibt ausschliesslich als Testhost.
- Lokalen Startpfad von Streamlit auf React/TypeScript mit FastAPI umgestellt. Start unter `127.0.0.1:8501`, SQLite-Migrationsprüfung und Instanzsperre bleiben aktiv. Streamlit-Code und Abhängigkeit bleiben vorläufig als technischer Rückweg.
- Gemeinde- und Rechtsformauswahl durchsuchbar gemacht. Die Suche filtert nur die Anzeige; vorhandene Auswahl bleibt erhalten, und es wird kein Registerabruf ausgelöst.
- Vereinsprofil-Formular wird beim Wechsel zwischen Anlegen und Bearbeiten sauber zurückgesetzt; ein nicht lesbarer Status des System-Schlüsselbunds wird nicht fälschlich als fehlender OpenAI-Schlüssel dargestellt.
- Rechercheübersicht und Ergebnislisten mit Suche/Statusfilter, Fortschrittsanzeige, manueller Wiederaufnahme nach Neustart, Ergebnispaginierung, Profilverwaltung, KI-Auswahl/Start/Übersicht und Einstellungen an die bestehende Speicher- und Service-Schicht angebunden. KI-Vorschau zeigt nur Mengen und übermittelt keine PDF- oder Organisationsauszüge.
- OpenAI-Startansicht erklärt PDF- und Organisationsdaten, möglichen Modelleinsatz, API-Kosten und den Hinweis, keine sensiblen PDF-Daten zu verwenden; der konkrete PDF-Text bleibt ausgeblendet.
- TypeScript-Prüfung und Vite-Build bestanden. Nach Entfernen der Unix-Launcher und Anpassung der Plattformtests: gezielte Plattform-/API-/Start-/Projektstrukturprüfungen 25 bestanden; vollständige Python-Suite 384 bestanden (68,12 s).
- Vor der Windows-only-Entscheidung lieferte ein isolierter Webstart auf Linux für Seite, Bundle und API HTTP 200; fremder Host HTTP 403. Danach zusätzlich bestätigt: aktueller Produktstart auf Linux wird vor Datenmigration abgewiesen; temporärer Datenordner bleibt unberührt.
- `git diff --check` und Python-Kompilierung bestanden. Keine Register-, Zefix- oder KI-Live-Abfrage und keine produktiven Arbeitsdaten geöffnet.
- Technische Git-Checkpoints: `99188a6`, `5dc3c59`, `33ad31a`. Browser-/Tastatur-/Zoom- und echter Windows-Start offen; Chromium kann auf dem Linux-Testhost mangels `libnspr4.so` nicht starten. Noch keine Benutzerabnahme, kein RC-Tag und kein Push.

## Unveröffentlicht – Meine Recherchen (UI-Paket 3)
- Übersicht mit Gemeinde, Datum, Anzahl gespeicherter Organisationen, Status, Suche und Statusfilter. Auswahl und Rückkehr zur Übersicht erhalten die Filter. Nach Downloadstart öffnet sich direkt die Detailansicht. Excel wird erst dort vorbereitet. Die Übersicht liest Metadaten und zählt gespeicherte Einträge in SQLite ohne Schemaänderung.
- Sieben Offline-Tests bestanden, darunter Hauptnavigation und XLSX-Rücklesen mit openpyxl ohne NumPy. Tabellenanzeige und laufender Download simuliert. Gesamtsuite, Browser-, Tastatur- und Plattformabnahme offen. Git-Checkpoint mangels Repository nicht möglich.

## Unveröffentlicht – KI-Bewertungen (UI-Paket 2)
- Vorbereitung, Start und Ergebnisse getrennt. Aufklappbare OpenAI-Vorschau mit PDF-Text, Organisationsfeldern und maximaler Anfragezahl. Vorschau und Ausführung nutzen dieselben lokalen Ausschluss- und Längenprüfungen.
- Fünf Offline-Tests bestanden. OpenAI und Tabellenanzeige simuliert, da das vorhandene PyArrow für Windows gebaut ist. Gesamtsuite, Browser, Tastatur und Plattformabnahme offen. Kein Git-Checkpoint ohne Repository.

## Unveröffentlicht – Vereinsprofile (UI-Paket 1)
- Profilkarten mit lesbarer Textvorschau, getrenntem Anlegen und Bearbeiten, vorausgefülltem Namen, Warnung beim PDF-Wechsel und Speicherbestätigung. Beim Bearbeiten bleibt ein PDF erforderlich.
- Drei Streamlit-AppTests mit temporärer SQLite-Datenbank bestanden. PDF-Extraktion simuliert. Gesamtsuite, Browser-, Tastatur- und Plattformabnahme offen. Im bereitgestellten Arbeitsordner fehlt die Git-Historie.

## Unveröffentlicht – KI-Bewertungen auf einer Seite
- Recherche, Vereinsprofil, Umfang, ausdrücklicher Start, Fortschritt und Excel-Ergebnisse sind auf einer Seite. Die Auswahl bleibt für weitere Läufe in der Sitzung erhalten. Die Vorauswahl «Nur unbewertete Organisationen» erleichtert die Fortsetzung längerer Listen.
- In Chromium standen die Ergebnisse vor dem ersten Start bereit. Zwei Starts mit beibehaltener Auswahl wurden mit simulierter Antwort bei breitem und schmalem Fenster geprüft. Gesamtsuite: 360 bestanden, zwei bekannte Fehler bei der technischen Excel-Kopfzeile und einem beschädigten historischen Importstand. Keine echten API- oder Registerabfragen. Windows-Abnahme offen. Git-Historie fehlt im Arbeitsordner.

## Unveröffentlicht – Übersichtliche Rechercheansichten
- Ladehinweise bei Zefix-Prüfung, Katalogaktualisierung, lokaler Modellsuche und Modellauswahl, PDF-Verarbeitung und Excel-Vorbereitung. Beide Zefix-Aktionen mit verzögerten simulierten Antworten in Chromium geprüft. 45 gezielte Offline-Tests bestanden.
- Abgeschlossene Recherchen und manuelle Listen öffnen mit kompakter Statuszeile im Ergebnisbereich. Bei pausierten und laufenden Recherchen bleiben Fortschritt und Teilstand sichtbar. Abgeschlossene und pausierte Ansichten in Chromium mit synthetischen Daten geprüft. 41 gezielte Offline-Tests bestanden.
- Technische Abrufzähler stehen unter «Abrufdetails». Im Trefferzahl-Schritt lässt sich die Abrufgeschwindigkeit aufklappen. Die gewählte Geschwindigkeit bleibt sichtbar.
- 41 gezielte Offline-Tests bestanden. Abrufdetails, Tastaturbedienung und direkt sichtbarer Excel-Download in Chromium geprüft.

## Unveröffentlicht – Ein Vereinsdossier für Ollama und OpenAI
- Die Einstellungen öffnen mit geschlossenen, einzeln aufklappbaren Abschnitten. Der KI-Anbieter ist im Titel sichtbar. In Chromium mit Maus und Tastatur geprüft, 15 gezielte Offline-Tests bestanden.
- Die Prüfung des Modellzugriffs zeigt während der Wartezeit einen Ladehinweis. Ladehinweis und Ergebnis in Chromium mit simulierter Antwort geprüft.
- Ein PDF pro Vereinsprofil. OpenAI erhält den ausgelesenen Text erst beim ausdrücklichen Bewertungsstart. Die bestehende Bestätigung erklärt die Übermittlung und mögliche Trainingsnutzung.
- Alte Bewertungen mit abweichendem Profiltext werden als veraltet angezeigt. Frühere Textauszüge bleiben in der lokalen Datenbank.
- 14 gezielte Offline-Tests bestanden. Gesamtsuite: 361 bestanden, zwei Fehler bei der technischen Excel-Kopfzeile und bei der Behandlung eines beschädigten historischen Importstands. In Chromium unter Linux wurden PDF-Upload, Hinweis auf zwei Fensterbreiten und der ausdrückliche Start per Tastatur mit simulierter OpenAI-Antwort geprüft. Keine echten OpenAI- oder Registeraufrufe. Windows-Abnahme und Git-Checkpoint sind offen. Dem Arbeitsverzeichnis fehlt die Git-Historie.

## Unveröffentlicht – Optionale OpenAI API
- KI-Anbieter in den Einstellungen wählen und den OpenAI-Schlüssel im System-Schlüsselbund verwalten. Ollama bleibt voreingestellt. Der manuelle Modellzugriffstest sendet keine Bewertungsdaten.
- OpenAI erhält höchstens zehn Anfragen pro bestätigtem Lauf. Die Vorschau zeigt die zu übermittelnden Felder und den separat freigegebenen Profiltext. Die Bewertungen speichern Anbieter und Modell.
- Sechs isolierte Prüfungen mit SQLite, simuliertem Schlüsselbund, UI und API sowie 14 Regressionen aus dem vorherigen Korrekturpaket bestanden. pytest-Suite, Streamlit-AppTests und praktische Abnahme stehen aus. Details in docs/43_OpenAI_API.md.

## Unveröffentlicht – Korrekturen nach Code-Review
- Die erste Bestätigung des lokalen Modells erhält den laufenden KI-Schritt. Ein späterer Wechsel sperrt die bisherige Auswahl. Offensichtliche Platzhalter als Prüfhandlung werden abgelehnt. Die Prüfung bleibt heuristisch.
- HTTP-Weiterleitungen lassen den Eintrag offen. Der Worker meldet auch ausgefallene Speicherzugriffe bei der Fehlerbehandlung. Die Migration übernimmt die längere gültige Wartefrist. Bestehende aktive Datenbanken werden nicht neu migriert.
- Vollprüfung im Launcher und einmal je Streamlit-Sitzung, danach Schema und bestätigten Migrationsstand prüfen. Eine Modellauswahl je Ergebnisliste und Excel-Snapshot. Gemeinsame Rechtsformzuordnung für Cache und Abruf. Eigene Module für Excel und KI-Antwortprüfung, direkte SQLite-Zugriffe für Profile, Rechercheparameter und Modellspeicherung.
- 14 isolierte Offline-Prüfungen bestanden mit synthetischen Daten, SQLite und simulierten externen Schnittstellen, UI und Arbeitsmappe. Bei 1’000, 10’000 und 50’000 Datensätzen jeweils eine Modellabfrage pro Liste, Übersicht und Veraltet-Filter. Bei 50’000 Datensätzen dauerte die Vollprüfung in einem Einzelversuch 817 ms, die Folgeprüfung 0,32 ms. Keine Messung der Browserlaufzeit.
- pytest und Projektabhängigkeiten fehlen in der Prüfumgebung. Vollständige Testsuite, echte XLSX-Datei, Streamlit-AppTests, Browser, Windows und lokale Modellinferenz offen. Keine Live-Registerabfragen. Kein Git-Checkpoint möglich, da die Historie im Arbeitsverzeichnis fehlt.

## v0.9.22-rc.2 – AI Assessment Optimisation
- Ausdrücklich beauftragte drei fachliche Kategorien, kompakter vereinsunabhängiger Prompt, JSON mit konkreter Abklärungsfrage, minimale lokale Ausschlusslogik und begrenzter Ortskontext. Keine Scores. Alte Ergebnisse als veraltet; SQLite-Schema und sechs sichtbare Excel-Spalten bleiben.
- Originale Referenzkategorien/Prompt für A–E als QA-Baseline erhalten, neuer 80er-Entwurf und zehn Zusatzdiagnosen, Varianten F/G für neue produktive Logik und Thinking-Vergleich. Produktive Modellparameter unverändert.
- 335 Offline-Tests bestanden; Streamlit-Modul nicht ausgeführt. Keine echten Register-/KI-Aufrufe, keine Datenmigration, keine neuen Bibliotheken. Modellabnahme und SEC-01 offen. Details: docs/41_AI_Assessment_Optimisation_v0.9.22-rc.2.md und docs/42_Reference_Catalogue_v0.9.22-rc.2.md.

## v0.9.22 – AI Assessment Quality (QA-Checkpoint)
- Alle 80 synthetischen Referenzfälle einzeln fachlich geprüft: 60 tragfähige modellbasierte Sollwerte, zehn Grenzfälle zur Entscheidung, zehn lokale Entscheidungen geprüft. Keine Sollwerte oder Bewertungsregeln geändert.
- Separates, standardmässig rein lesendes Offline-Plan-/lokales Vergleichsskript; reale Inferenz ausschliesslich nach bewusstem `--run`, nur benannte lokale Modelle, isolierte synthetische Daten. Sechs optionale Zusatzdiagnosen separat.
- 305 Offline-Tests bestanden, acht Streamlit-Fälle nicht ausgeführt; keine echte Modellinferenz, keine Registerabfragen. Produktiver Anwendungscode und Versionsanzeige v0.9.21-rc.2 unverändert. Abnahmekriterien sind Vorschläge. Details: docs/archiv/39_AI_Assessment_Quality_v0.9.22.md und docs/40_AI_Reference_Review_v0.9.22.md.

## v0.9.21-rc.2 – Security Corrections
- SEC-02, SEC-03, QA-03, QA-04: private POSIX-Rechte, Modellidentitätsprüfung, konfliktgeprüftes einzelnes Vereinsprofil samt PDF und konsistente Recherchefortschritte korrigiert.
- SEC-01: Mindestversionen Streamlit 1.54.0 und pypdf 7.2.0 angehoben; Paketdownloads fehlgeschlagen, Installation und Sicherheitsabnahme bleiben offen.
- 297 Offline-Tests bestanden, 0 fehlgeschlagen, Streamlit-Modul (8 Fälle) übersprungen. Linux-Zwei-Benutzer-Rechteprüfung bestanden. Keine echten Register-/KI-Aufrufe, kein Schemawechsel oder Designänderungen. Details: docs/daten-und-sicherheit/38_Security_Corrections_v0.9.21-rc.2.md.

## v0.9.20-rc.2 – Database Corrections
- Ausschliesslich die freigegebenen Befunde QA-01 und QA-02 korrigiert: logische JSON-Prüfung aller zehn Nutzlastspalten zusätzlich zu SQLite-Struktur- und Fremdschlüsselprüfung; Start und Altdatei-Bereinigung bei fehlerhafter Datenbank blockiert. Keine automatische Reparatur oder Löschung.
- Bereits vorhandener Profiltext darf unter derselben Versionskennung nicht geändert werden. Identischer Text mit geändertem Vereinsnamen bleibt zulässig; historische Platzhalter ohne Nutzlast bleiben zulässig. Kontrollierte Fehlermeldung, kein neues Design.
- 281 Offline-Tests bestanden (23 zusätzliche Fälle und zwei bisherige XFAIL jetzt bestanden), 0 fehlgeschlagen, Streamlit-Modul mit acht Fällen nicht ausgeführt. Keine neuen Abhängigkeiten, kein Schemawechsel, keine produktiven Daten oder Registerabfragen. Details: docs/daten-und-sicherheit/36_Database_Corrections_v0.9.20-rc.2.md.

## v0.9.20 – Database Quality Assurance (RC)
- Freigegebene synthetische Datenbankprüfung mit 100 bis 10’000 Organisationen, Backup/Restore über SQLite Backup API im Test, Prozessabbruch und SQL-Abfragepläne. Keine Live-Aufrufe.
- Zwei bekannte Befunde als strikte XFAIL-Tests dokumentiert; keine Korrektur ohne Freigabe. Keine funktionale Produktänderung, nur Versionsanzeige, Tests und Dokumentation. Details: docs/daten-und-sicherheit/35_Database_QA_v0.9.20.md.

## v0.9.19 – Cross-Platform Support (RC)
- Gemeinsame Anwendung für Windows, macOS und Linux; POSIX-Installations- und Startskripte sowie macOS-Launcher. Betriebssystemspezifische lokale Datenpfade und explizite sichere Keyring-Backends; bestehender Windows-Pfad und Service-ID unverändert.
- SQLite-Schema, Migration, UI-Design, Register- und KI-Fachlogik unverändert. Keine neuen Abhängigkeiten; keine Datenübertragung zwischen Plattformen, keine Veröffentlichung. Separates v0.9.18-Datenbank-QA bleibt offen.
- 247 Offline-Tests bestanden (16 neue), Streamlit-Modul übersprungen. Linux-SQLite-Neuinitialisierung und simulierte Systemanbindungen geprüft. Keine Live-Registerabfragen oder Inferenz. Plattform-Desktop-Abnahme offen. Details: docs/archiv/34_Cross_Platform_v0.9.19.md.

## v0.9.17-rc.2 – Altdatei-Bereinigung und Git-Datenschutz
- Übernommene unveränderte JSON-/JSONL-Altdateien werden nach verifizierter SQLite-Aktivierung und Prüfsummenabgleich aus dem aktiven Ordner entfernt. Bestehendes Altbackup, unbekannte/geänderte Dateien und PDFs bleiben erhalten.
- Git-Ausschlüsse ergänzt, zwei echte Organisationsnamen im aktuellen Referenzbericht anonymisiert. Historische Bundles privat halten; keine Historienumschreibung oder Veröffentlichung.
- 231 Offline-Tests bestanden (8 neue), Streamlit-Modul übersprungen. Keine zusätzlichen Registerabfragen oder echte Inferenz. Windows-Prüfung offen. Details: docs/daten-und-sicherheit/33_Legacy_Cleanup_Privacy_v0.9.17-rc.2.md.

## v0.9.17 – Data Migration (RC)
- Aktive SQLite-Datenhaltung nach verifizierter einmaliger Migration im Launcher; vollständige lokale Original-Sicherung mit SHA-256-Abgleich, lesendes Journal-Replay, Staging-Import mit Roundtrip- und Integritätsprüfung. Alte Dateien unverändert; kein Dual-Write oder Fallback. Schema 2 ergänzt Recherchezeitstempel und Migrationsbericht.
- Recherchen, Fortschritt/Outcomes, inkrementelle Ergebnis- und Bewertungswrites, Profile/Versionen, Modellwahl, Kataloge, Zugangseinstellungen, Register-Cache und Anfragezustand auf SQLite umgestellt. PDFs und Credential Manager unverändert. Keine neuen Funktionen, UI-Änderungen (ausser Version) oder Abhängigkeiten.
- 223 Offline-Tests bestanden (23 neue), acht Streamlit-Fälle im übersprungenen Modul; synthetischer Kurzbenchmark 100/1’000 Organisationen, keine echte Inferenz oder Registerabfragen. Reale Windows-Migration, Browser, vollständige Belastungs- und Backup-/Restore-Prüfung offen. Details: docs/daten-und-sicherheit/32_Data_Migration_v0.9.17.md.

## v0.9.16 – SQLite Foundation (RC)
- Isolierte SQLite-Zugriffsschicht mit Schema-Version 1, Fremdschlüsseln, Transaktionen und Revisionsschutz. Recherchespezifische Registerdaten, Fortschritte, Profil- und Bewertungshistorie, Modelle, Einstellungen, Cache und Anfragezustand getrennt speichern.
- Noch keine Datenmigration und keine Aktivierung im Produktivpfad; JSON/JSONL, UI (ausser Versionsanzeige), Excel, KI und Registerzugriffe unverändert. Keine neuen Abhängigkeiten. 200 Offline-Tests bestanden (15 neue), acht Streamlit-Fälle im übersprungenen Modul; keine echten Register- oder Ollama-Aufrufe. Details: docs/daten-und-sicherheit/31_SQLite_Foundation_v0.9.16.md.

## v0.9.15 – Classic Navigation (RC)
- Vier kompakte Hauptlaschen direkt nebeneinander; aktive Lasche hellblau unterstrichen, keine gefüllten Hauptschaltflächen. Wortmarke ohne Untertitel; Recherche-Unterlaschen gemäss freigegebenem Entwurf.
- Navigation und bestehende Arbeitsstände unverändert. 185 Offline-Tests bestanden (zwei neue), Streamlit-Testmodul übersprungen. Keine Registerabfragen. Browser-/Windows-Abnahme offen. Details: docs/oberflaeche/30_Classic_Navigation_v0.9.15.md.

## v0.9.14 – Recherchebezogene Abrufgeschwindigkeit (RC)
- Abrufgeschwindigkeit in Schritt 3 vor der Trefferzählung auswählen; im Auftrag speichern, bei Bestätigung und Fortsetzung anzeigen. Einstellungs-Karte entfällt.
- Keine pauschale 60-Sekunden-Sperre bei HTTP 429/503 ohne Retry-After, keine zusätzliche Sperrfrist nach ausgeschöpften Wiederholungen. Startschaltflächen nicht durch Wartefristen deaktivieren; kein Sperr-Countdown, kein Aktualisieren-Button. Reguläre Anforderungsabstände, Serialisierung und ausdrückliche Serverfristen bleiben.
- Kompakte Bestätigung; KI-Modellauswahl ohne Platzhaltereintrag. 183 Offline-Tests bestanden, Streamlit-Modul übersprungen. Keine Live-Registerabfragen. Details: docs/register/29_Request_Workflow_v0.9.14.md.

## v0.9.13 – Final Quality Assurance (RC)
- KI-Batch: inkrementelle durabel gesicherte JSONL-Updates statt vollständiger Wiederholung pro Organisation; Legacy-Listen journalisieren, fehlendes Journal und veraltete Sequenz sicher abweisen.
- Excel: direkter Zeilenzähler statt wiederholter max_row-Suche; sechs Nutzspalten, Textschutz und Historie unverändert.
- Kontrollierte Fehler bei beschädigten lokalen Daten; Loopback/Telemetrie auch in Projektkonfiguration gesetzt. README konsolidiert, Abnahme und Roadmap dokumentiert.
- 180 Offline-Tests bestanden, 8 Streamlit-Fälle im übersprungenen Modul; 12 neue Testfälle. Synthetischer Lasttest bis 10’000 Organisationen; 10 deterministische von 80 Referenzen geprüft. Keine neuen echten Register- oder Ollama-Aufrufe. Windows/Browser/echte KI/Abhängigkeitssicherheitsprüfung offen. Details: docs/archiv/27_Final_Quality_Assurance_v0.9.13.md.

## v0.9.12 – Local Model Selection (RC)
- Lokal installierte Completion-Modelle über Ollama erkennen, erkennbare Cloud- und reine Embedding-Modelle ausschliessen, Name und Digest ausdrücklich speichern. Keine automatische Inferenz, kein Modell-Download oder Fallback.
- Modellwechsel invalidiert nicht passende Bewertungen und Excel-Cache; Historie bleibt. Modell vor Start prüfen und während des Laufs im Prozess sperren.
- 168 Offline-Tests bestanden, Streamlit-Modul mit 8 Fällen übersprungen; keine echten Register- oder Ollama-Aufrufe. Windows-/Browser-/Modellprüfung offen. Siehe docs/26_Local_Model_Selection_v0.9.12.md.

## v0.9.11 – Vertical Wizard & UI Refinement (RC)
- Vertikale Schrittnavigation für beide Wizards, grössere Kopf- und Fusszeile, hellgraue Arbeitsfläche, weisse Inhaltskarten und grössere Typografie.
- Rechtsformen bei neuen Recherchen zunächst leer; mindestens eine erforderlich. Auswahl beim Zurückgehen erhalten, nach erfolgreichem Downloadstart oder Katalogaktualisierung zurücksetzen. Kein automatischer Registerabruf.
- 161 Offline-Tests bestanden; Streamlit-Modul übersprungen. Keine Live-Registerabfragen, keine echte Modellinferenz; Windows-/Browserabnahme offen. Siehe docs/oberflaeche/25_Vertical_Wizard_v0.9.11.md.

## v0.9.10 – Navigation & UI Simplification (RC)
- Horizontale Navigation, zwei Recherche-Laschen und Systemstatus in der Fussleiste. Rechtsformen als native Mehrfachauswahl-Chips; alle standardmässig ausgewählt.
- 16 Hinweise gemäss Freigabe beibehalten, 24 entfernt; Warnungen und situative Status bleiben.
- 158 Offline-Tests bestanden; Streamlit-Modul mit 7 Fällen übersprungen. Keine Live-Registerabfragen, keine echte Modellinferenz. Windows-/Browserabnahme offen. Fachlogik unverändert. Siehe docs/oberflaeche/24_Navigation_UI_Simplification_v0.9.10.md.

## v0.9.9 – Quality Assurance (RC)
- Ungültige vorhandene Schutzdatei (auch JSON null) führt zu Sperre statt Neuinitialisierung. XML-unzulässige Zeichen nur beim Excel-Export ersetzen, Originaldaten erhalten.
- 155 Offline-Tests bestanden, 1 Streamlit-Modul mit 7 Fällen übersprungen; fünf neue Regressionstestfälle inkl. simuliertem Ende-zu-Ende-Ablauf. HTTP-Schutz im Testlauf. Keine Live-Register- oder Ollama-Aufrufe.
- Funktionsumfang, UI, Bewertungsregelwerk und Speicherpfade unverändert. Windows-/Browser-/fachliche KI-Abnahme offen; siehe docs/archiv/23_Quality_Assurance_v0.9.9.md.

## v0.9.8 – Schnittstellenschutz (RC)
- Zentrale HTTP-Anfragesteuerung für LINDAS und Zefix; 5/10/30 s oder 5–120 s individuell, Standardwert 10 s. Keine parallelen Anfragen, persistierte Sperrfristen, Retry-After und begrenzte Fehlerwiederholung.
- Neue Einstellungskarte, Anzeige in Recherchebestätigung und Fortschritt; Pause während Wartezeit. Keine neue Wizard-Stufe, keine Änderung von KI, Export, Registerabfrageinhalt oder Speicheridentität.
- 150 Offline-Tests bestanden, ein Streamlit-Modul (7 Fälle) übersprungen. Keine Live-Registerabfragen, keine Windows-/Browserprüfung. Details: docs/register/22_Schnittstellenschutz_v0.9.8.md.

## v0.9.7 – Assessment Refinement (RC)
- Regelversion `fundraising-qualitative-v2`: offene Fundraising-Vorauswahl, gesamter Zweck und Zweckbindungen, differenzierte Behandlung operativer Unternehmen und Förderinstitutionen. Keine Bewertung regionaler Nähe; Sitzort aus Modell-Eingabe entfernt, ausdrückliche Fördergebietsrestriktionen bleiben relevant.
- Vier Kategorien, kurze Begründungen, Ausschlusslogik, Excel-Format, UI und Registerdienste unverändert. Alte Bewertungen automatisch veraltet, Historie bleibt erhalten.
- 123 Offline-Tests bestanden, Streamlit-Modul übersprungen. 80 synthetische Sollfälle als noch nicht fachlich abgenommener Referenzkatalog. Keine tatsächliche Qwen3-Inferenz, Registerabfrage oder Windows-/Browserprüfung. Details: docs/archiv/20_Assessment_Refinement_v0.9.7.md.

## v0.9.6 – Assessment Workflow Refinement (RC)
- Sieben eigenständige KI-Ansichten: Recherche, Vereinsprofil, Umfang, Bestätigung, Bewertung, Übersicht, Ergebnisse. Expliziter Einmalstart, kein Wiederanlauf beim Zurückspringen; vorhandene Bewertungen überspringen die Verarbeitung. Excel ausschliesslich in der Ergebnisansicht.
- Appweit fett gesetzte Titel (700), kontrastreiche Texte, Eingaberahmen und Fokusmarkierungen; Farben und bestehende Hauptnavigation unverändert. Sieben Schritte auf schmaler Arbeitsfläche horizontal scrollbar.
- Bewertungsmodell, Regelversion, Prompt, Datenhaltung, Excel-Format und Registerdienste unverändert. 120 Offline-Tests bestanden; 1 Streamlit-Modul mit 6 Fällen übersprungen. Keine Registerabfrage oder echte Ollama-Inferenz; keine Browser-/Windows-Abnahme. Details: docs/archiv/19_Assessment_Workflow_v0.9.6.md.

## v0.9.5 – Qualitative Fundraising Assessment (RC)
- Vier fachliche Kategorien statt numerischer Scores und Gewichtungen; eigene technische Status. Zwei Antwortfelder, maximal zwei kurze Sätze ohne wörtliche Belegpflicht. Profilbezogene Ethikprüfung bleibt. Ein Korrekturversuch mit konkreter Formatursache, Einzelfehler separat speichern.
- Alte Bewertungen als veraltet anzeigen, ohne Umrechnung; lokale Historie erhalten. Separate Bewertungsfilter und Statuszahlen. Excel: unveränderte sechs Nutzspalten, Kategorien statt Zahlen, kein Beleg-/Scorefeld im technischen Bewertungsblatt.
- Bestehendes UI, Registerdienste, Datenpfade und lokales Modell unverändert; nur Statusdarstellung angepasst. 118 Offline-Tests bestanden, 1 Streamlit-Testmodul mit 6 Fällen übersprungen. Obsolete numerische Tests durch qualitative Vertragstests ersetzt. Acht Originalreferenzen offline mit sechs simulierten Modellantworten und zwei tatsächlichen lokalen Ausschlüssen geprüft. Keine echte Modellinferenz, keine neuen Registerabfragen. Windows-/Browserabnahme offen. Details: docs/archiv/18_Qualitative_Assessment_v0.9.5.md.

## v0.9.4 – Research & Analysis Separation (RC)
- Eigene Sidebar-Gruppe Analyse mit KI-Bewertungen. Vier getrennte Aufgaben (Recherche, Profil, Umfang, Bestätigung), native klickbare erreichte Schritte, Fortschritt nach explizitem lokalem Start, Ergebnistabelle und Statuszahlen. Vorhandene Bewertungen ohne neue Inferenz ansehen.
- Meine Recherchen enthält Registerdaten, Downloadfortschritt und manuelle Ergänzungen. KI-Bedienelemente entfernt. Register- und profilbezogene Excel-Listen in den jeweiligen Bereichen; nur noch ein Downloadbutton, konsistenter lokaler XLSX-Snapshot pro Sitzung, Aktualisierung bei geändertem Stand.
- Bewertungsregelversion, KI-Dienste, Registerdienste, Datenformat, sechs Excel-Spalten und Farbsystem unverändert; kein neuer Live-Abruf oder Ollama-Aufruf.
- 116 Offline-Tests bestanden (6 zusätzlich); Streamlit-Testmodul mit 6 Fällen übersprungen (Streamlit fehlt). Syntax, Git-Diff und Release-Integrität separat geprüft. Windows-/Browserabnahme und echte Bewertungsqualität offen. Details: docs/archiv/17_Research_Analysis_Separation_v0.9.4.md.

## v0.9.3 – AI Reliability (RC)
- Vereinfachtes JSON-Schema, unabhängig validierte Einzelkriterien, gezielte einmalige Reparatur mit konkreter Fehlerursache, Teilbewertungen statt vollständigem Verlust gültiger Kriterien.
- Regelversion v3: klarere Abgrenzung der Themen-/Förderpassung, vorsichtige Einordnung der Unterstützung von Initiativen; keine Änderung der Gewichte oder des Glücksspielausschlusses. Kürzere Gründe und technische KI-Diagnose im bestehenden ausgeblendeten Bewertungsblatt.
- Zwölf zusätzliche Tests; 110 bestanden, ein Streamlit-Modul übersprungen. Acht Originalreferenzen mit lokalem Vereinsprofil und simulierten Antworten geprüft. Echte Ollama-Inferenz offen. Keine Register-Live-Abfragen, keine UI-Umgestaltung. Details: docs/archiv/16_AI_Reliability_v0.9.3.md.

## v0.9.2 – AI Assessment Quality (RC)

- Profilbezogene Ausschlussprüfung vor Modellinferenz, insbesondere eindeutiger Glücksspielzweck bei dokumentierter Kinderschutzregel; zusätzliche konkrete Ausschlussphrasen im Profil-PDF.
- Strukturierte Kriterien, wörtliche Belege, konservative Themen-/Negationsprüfung und durch Fundspace berechnete vorläufige Gewichtung 30/30/25/15; keine freien Modell-Gesamtscores oder freien Modellbegründungen.
- Eine lokale Korrektur bei ungültiger Modellantwort; Einzelfehler speichern und fortfahren, System-/Speicherfehler stoppen. Alte Regelversionen automatisch veraltet, Historie erhalten, Einzelkriterien in Excel-Metadaten.
- UI-Layout, Registerdienste, Datenpfade und sechs sichtbare Excel-Spalten unverändert.
- Tests: 98 bestanden, Streamlit-Testmodul mangels Streamlit übersprungen. Syntax und diff --check bestanden. Tatsächliches Vereins-PDF mit zwei Glücksspiel-Referenzzwecken ohne Modellinferenz geprüft. Keine neuen Register-Live-Abfragen, keine tatsächliche Ollama-Inferenz, keine Windows-/Browserabnahme. Fachliche Kalibrierung bleibt offen.

## v0.9.1 – Ein Wizard-Schritt, eine Aufgabe (RC.1)
- Bestandsprüfung: Gemeinden und Rechtsformen je eine Hauptaufgabe; Umfang enthielt zwei; Bestätigung nur Kontrolle und Start. Zefix-Ersteinrichtung bleibt separate Voraussetzung.
- Trefferzahl und Umfang auf eigenständige Wizard-Seiten verteilt. Fünf direkt klickbare Schritte; Suchkriterien als kompakter Hinweis, Trefferzahl im Umfang nur als Ergebnis, Bestätigung ohne redundante Ändern-Schaltflächen.
- Manuelle Zählung und Start, gültige Suchsignatur und positive Trefferzahl sowie gültiges Limit vor Bestätigung erforderlich. Keine Änderung an Registerdiensten, KI, Speicher oder Excel. Keine externen Abfragen.
- 83 Tests bestanden (8 zusätzliche Fälle), fünf Streamlit-Integrationstests nicht ausgeführt (Streamlit fehlt). Browser-/Windows-Abnahme offen.

## v0.9.0 – Fundraising Intelligence (RC.1)
- Bestehende lokale KI-Bewertung mit strukturiertem Antwortschema, wörtlicher Belegprüfung, kontrollierten Fehlern und lokalem Modellcheck erweitert. Keine externen KI-Aufrufe durch Fundspace, keine automatischen Modell-Downloads.
- Bewertungsgrundlage und Modell-Digest nachvollziehbar gespeichert, frühere Bewertungen intern erhalten, gezielte Neubewertung veralteter Ergebnisse. Sechs Excel-Nutzspalten unverändert, zusätzliches verborgenes Bewertungsblatt.
- Keine Designumgestaltung; bestehende KI-Bereiche funktional ergänzt. Registerdienste unverändert. 75 Tests bestanden (18 neu), fünf Streamlit-Fälle nicht ausgeführt; sechs vorhandene Datensätze und echtes Profil mit simulierten KI-Antworten verarbeitet. Keine neuen Live-Registerabfragen, keine echte Ollama-Inferenz. Score bleibt experimentell; semantische Evidenzqualität, Browser und Windows offen. Siehe docs/archiv/14_Fundraising_Intelligence_v0.9.0.md.

## v0.8.1 – Light Workspace & Navigation (RC.1)
- Freigegebene helle Designvorschau: Navy-Sidebar und heller Hauptbereich, dezente Kartenrahmen und dunkle Überschriften, Blau für aktive Aktionen.
- Vier Sidebar-Bereiche über die Fensterhöhe verteilt, grössere Mindestabstände und scrollbarer Fussbereich bei kurzer Fensterhöhe.
- Native klickbare Stepper-Kreise und Labels ersetzen den zusätzlichen Expander. Erreichte Schritte direkt anwählbar, nicht erreichte gesperrt. Auswahl bleibt erhalten; Änderungen entwerten weiterhin Treffer und Bestätigung.
- Gemeindeauswahl, Registerschnittstellen, Speicher, KI und Excel unverändert. Keine externen Abfragen, keine neue Diagnosefunktion, keine zusätzlichen Abhängigkeiten.
- 57 Tests bestanden (vier neue Fälle), ein Streamlit-Modul mit fünf Fällen nicht ausgeführt (Streamlit fehlt). Syntaxprüfung bestanden. Browser- und Windows-Abnahme noch offen.

## v0.8.0 – Registerrecherche und Datenqualität (RC.1, zur technischen und fachlichen Abnahme)
- Amtliche RDF-Beispiele und OpenAPI 2.7.2.4 geprüft; Rechtsformfilter über eCH-0097-URI, offizieller LINDAS-Endpunkt und Graph. BFS-IDs Rapperswil-Jona 3340, Eschenbach SG 3342. Keine eigene Live-Abfrage ausgeführt.
- Vorsorglich offene LINDAS-Kerndaten statt regionaler REST-Detailserie; Zefix-Verbindung und amtliche Listen weiterhin manuell prüfbar/aktualisierbar. Individuelle REST-Nutzungsbedingungen und gezielte Detailergänzung offen. Abweichung zur Abnahme vorlegen.
- JSONL-Ergebnisjournal mit fsync vor Fortschritt, atomarer kleiner Checkpoint, Wiederaufnahme und Sicherung einer beschädigten letzten Zeile. Migration bei manuellem Fortsetzen; vor Wechsel Datenordner sichern. Alte Versionen können migrierte Aufträge nicht vollständig lesen.
- Rechercheübergreifender Cache für öffentliche LINDAS-Daten (24 Stunden), stabile EHRA-URI, keine Übernahme von Notizen oder Bewertungen. Dubletten, Abweichungen, fehlende Daten, Identitätswidersprüche, Fehler und Retry-After differenziert. Export behält sechs Nutzspalten; technische Verarbeitungsereignisse ausgeblendet.
- Letzte Zefix-Prüfung samt Zeitpunkt, manuelle Aktualisierung der amtlichen Listen und verständliche Fortschrittsinformationen. Bestehendes Design und Datenpfade erhalten. Kontrollierter Live-Testplan in docs/register/12_Register_Research_v0.8.0.md.
- 53 Tests bestanden, ein Streamlit-Modul (5 UI-Fälle) übersprungen, Syntaxprüfung bestanden. Keine Live-, Browser-, Windows- oder Ollama-Abnahme; kein prozessübergreifender Schreibschutz, kein automatischer Wiederaufbau eines vollständig zerstörten Checkpoints. RC, nicht produktiv freigegeben.

## v0.7.9 – Benutzerabnahme erteilt (28.11.2026)
- Ausdrückliche Benutzerabnahme im Chat nach Freigabe der Designvorschauen. Finaler Tag `v0.7.9` auf unverändertem RC-Commit `922a1ca`. Praktischer Browser-/Windows-Test nicht gesondert belegt; offene technische Prüfungen bleiben offen.
- Sequentieller Wizard: Gemeinde- und Rechtsformauswahl mit Hilfe darunter, unabhängig von Fensterbreite. Suchkriterien, LINDAS und Zefix im Umfang untereinander.
- Zefix-Karte und Umfangsauswahl erst nach gültiger positiver Trefferzahl; bei null Treffern, Fehler oder ungültiger Suchsignatur bleibt die Bestätigung gesperrt. Alte Bestätigung bei erneuter Zählung verwerfen.
- Umfangsauswahl präzise als Registereinträge bezeichnet; alter Auswahlzustand kompatibel. Full Navy, Sidebar, Stepper, Fachlogik und Speicherpfade unverändert.
- 39 Tests bestanden, davon neun neue Fälle mit simulierter UI. Streamlit-Testmodul (5 Fälle) mangels Streamlit übersprungen. Browser-/Windows-Abnahme offen. Keine neuen Abhängigkeiten oder Live-Abfragen.

## v0.7.8 – zur Abnahme
- Deutlich grösserer Wizard-Stepper: 56 px Kreise, 22 px Zahlen, 20 px Schrittnamen, 16 px Status, 18 px Fortschrittstext; responsive Stufen für schmale Arbeitsbereiche.
- Sidebar mit 12 px Menüabständen, 32 px Gruppentrennung, separaten Statusabständen und flexiblem Footer-Container.
- Tests: 30 bestanden, ein Streamlit-Testmodul (5 Fälle) mangels Streamlit übersprungen. Zusätzlicher isolierter Chromium-Test ohne Ergebnis (Timeout); Browserabnahme offen.
- Fachlogik, Farben, Speicherpfade und Zugangsdaten unverändert.

## v0.7.7 – zur Abnahme
- Zentrales Grössensystem: 32 px Seitentitel, 16 px Navigation, 48 px native Bedienelemente, 280 px Sidebar, 20 px Icons und 32 px Inhaltsgruppenabstand. Lesbarere Hilfetexte.
- Formularseiten linksbündig, maximal 1440 CSS-px; Stepper auf 880 CSS-px und Gemeindeauswahl auf 720 CSS-px begrenzt. Ergebnisansicht bleibt breit. Farben unverändert.
- Sidebar-Fusszeile über flexible native Container und Wrapper am unteren Rand vorgesehen, bei kurzen Fenstern scrollbar. Tatsächliche Position im Browser noch offen.
- 28 Tests bestanden, fünf Streamlit-AppTest-Fälle in einem Modul mangels Streamlit nicht ausgeführt. Syntaxprüfung bestanden. Keine neuen Abhängigkeiten, keine Registerabfrage; Fachlogik, Datenpfade und Startskripte unverändert.

## v0.7.6 – zur Abnahme
- Durchgehend Navy, kein separater äusserer Arbeitsrahmen, flexible Breite ohne 960-px-Grenze. Flexible Seitenabstände, weisse Inhaltskarten und bestehende Typografie.
- Neue gruppierte native Sidebar mit linksbündigen Icons/Labels, aktivem Zustand, Hover/Fokus und Systemstatus/Version im unteren Bereich; keine zusätzliche Registerabfrage.
- Responsive Spalten für Gemeinden, Rechtsformen und Umfang; bei schmaler Arbeitsbreite gestapelt. Durchsuchbare Auswahl bleibt erhalten. Navigation rechts/links getrennt, Tabellen volle verfügbare Breite.
- Designsystem, Patterns, Checkliste und AGENTS.md aktualisiert. Fachlogik, Datenspeicherung und Startskripte unverändert.
- 25 Tests bestanden, Streamlit-Testmodul mit fünf Fällen mangels Streamlit übersprungen. Syntaxprüfung bestanden. Browser-/Windows-/Auflösungsabnahme offen; keine neuen Abhängigkeiten oder Live-Abfragen.

## v0.7.5 – zur Abnahme
- Gemeinsamer Navy-Arbeitsrahmen auf hellgrauem Hintergrund, weisse Inhaltskarten für alle vier Hauptseiten. Bündige Kopfzeilen, separater Kartenkörper und gruppierte native Widgets.
- 32 px Innenabstand, 24–32 px Gruppen-/Abschnittsabstand, Zeilenhöhe 1,6; kleinere Abstände auf schmalen Fenstern. Stepper für dunklen Hintergrund gestaltet, Navigation rechts/links getrennt.
- Hinweise und Auswahlstatus logisch gruppiert, redundante Statusuntertitel reduziert. Kontrastprüfung auf tatsächlich verwendete Farbpaare ausgerichtet.
- Zentrale Layout-Helfer, Designsystem, Patterns, Checkliste und AGENTS.md aktualisiert.
- 23 Tests bestanden; Streamlit-Testmodul (4 Fälle) mangels Streamlit übersprungen. Syntaxprüfung bestanden. Visuelle Browser-/Windows-Abnahme offen. Keine neue Abhängigkeit oder Live-Registerabfrage; Datenpfade und Fachlogik unverändert.

## v0.7.4 – zur Abnahme
- Quellcode unter `src/fundspace/` nach UI, Diensten, Speicherung und Design organisiert. Paketimporte und Testpfade angepasst.
- Windows-Startdateien im Hauptordner, prozesslokaler PYTHONPATH und Hinweis bei fehlender Installation.
- Bestehende Daten- und Schriftcache-Pfade, Zugangsdienst, UI und Fachlogik unverändert. Keine neuen Abhängigkeiten.
- 21 Tests bestanden; Streamlit-Testmodul (3 Fälle) mangels Streamlit übersprungen. Syntaxprüfung bestanden. Windows-/Browser-/Live-Registerabnahme offen.

## Git-Bereinigung (nach v0.7.3, keine neue Softwareversion)
- Sechs historische Release-Commits und RC-Tags rekonstruiert; bestehende fünf Tags unverändert.
- Technische Checkpoints von der fachlichen Abnahme getrennt; lokales vollständiges Bundle vorgesehen.
- Alle elf Original-ZIPs gegen die Tags geprüft; v0.7.3: 19 Tests bestanden, Streamlit-Testmodul übersprungen.
- Anwendungscode unverändert. Historische Releases bleiben unter ihren ursprünglichen Tags nachvollziehbar.

## v0.7.3 – zur Abnahme
- Sichtbare Produktmarke in Fundspace umbenannt; Wortmarke fundspace.
- Typografie, Farbpalette, Funktionen, Datenpfad und Credential-Manager-Dienstname unverändert.
- Historische Release-Namen bleiben erhalten.
- 19 Tests bestanden; Streamlit-Testmodul übersprungen. Browserabnahme offen.

## v0.7.2 – zur Abnahme
- Zentrale reduzierte Farbsemantik für Wizard, Ergebnisse, Vereinsprofile und Einstellungen.
- Kontrastreiche Kopfzeilen, identische Hilfeblöcke und textlich gekennzeichnete Zustände.
- 19 Fachtests bestanden, Streamlit-Testmodul übersprungen (3 Fälle). Farbpaare rechnerisch geprüft; Browserabnahme offen.

## v0.7.1 – zur Abnahme
- Verbundener Stepper, separate Navigation, gruppierte Umfangsauswahl und kompaktere Inhaltsbreite.
- LINDAS, Zefix, Trefferzahl, Verarbeitungslimit und lokale Speicherung im Kontext erklärt.
- Suchkriterien sichtbar; Anwendungstexte und verbindliche UI/UX-Regeln überarbeitet.
- Keine Änderung der Schnittstellen, Datenpfade oder Zugangsspeicherung.
- 16 Tests bestanden; 3 Streamlit-AppTest-Fälle nicht ausgeführt (Streamlit fehlt). Syntax- und Gitignore-Prüfung bestanden; Browserabnahme offen.

## v0.7.0 – zur Abnahme
- Ergebnisansicht vereinfacht; KI-Profilwahl und Umfang erst auf Wunsch.
- Verständliche Recherchebezeichnungen, kompakte Zefix-Einstellungen und einheitliche Fehlertexte.
- Excel-Snapshot nur auf Anforderung; technische Blätter ausgeblendet, sichtbares Informationsblatt.
- UI in eigenständige Module aufgeteilt; Fachtests und Streamlit-AppTest-Fälle ergänzt.
- 14 Tests bestanden; UI-Testmodul (2 Fälle) mangels Streamlit übersprungen. Kein Live-Registertest.

## v0.6.1 – zur Abnahme
- Einmaliger Bezug von Inter und Manrope samt OFL-Lizenzen bei Installation.
- Lokales Laden per CSS, Ersatzschriften bei fehlenden Dateien.
- Font-Cache in .gitignore; keine Schriftdateien im Release.

## v0.6.0 – zur Abnahme
- Umbenennung der sichtbaren Anwendung in Fundora.
- Lokales Typografiesystem mit Ersatzschriften, ohne externe Schriftabrufe.
- Datenpfad, Zugangsspeicherung und Importlogik unverändert.

## Nachträglich rekonstruierte Releases

### v0.5.0
- Wizard-Navigation und Design Patterns

### v0.4.0
- UI-Redesign

### v0.3.0
- Wizard und Downloadbegrenzung

### v0.2.0
- Registerimport

### v0.1.0
- Erste Entwicklungsversion

