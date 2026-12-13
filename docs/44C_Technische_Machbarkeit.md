# Phase C · Technische Machbarkeit und Architekturentscheid

**Stand** 13. Dezember 2026 · **Entscheidungsgrundlage** Phase A und abgenommene Richtung B mit geführter Recherche A · **Status** Untersuchung abgeschlossen, React/FastAPI-Versuch im Zielstack noch offen.

[Arbeitspaket 44](44_UX_Redesign_Frontend_Migration.md) · [Funktionsinventar Phase A](44A_Funktionsinventar_und_Nutzerwege.md) · [Designvergleich Phase B](44B_Designvergleich.md)

## Empfehlung

React und FastAPI bieten für die ausgewählte Arbeitsweise passende Gestaltungsmöglichkeiten. Der Quellcode ist teilweise zur Wiederverwendung geeignet. Eine Ablösung lässt sich aus dem jetzigen Nachweis noch nicht begründen. Für diesen Vergleich fehlen die Laufzeitabhängigkeiten und die Browserwerkzeuge für React, FastAPI, Streamlit, XLSX und pytest. Gemäss Projektfreigaben darf ich keine Pakete installieren.

**Vorschlag:** React mit TypeScript und Vite als Frontend, FastAPI als lokale Schnittstelle und die vorhandenen Python-Services und SQLite-Zugriffe als Backend-Kandidat weiter untersuchen. Voraussetzung für eine Migrationsentscheidung sind ein ausdrücklich genehmigter, isolierter Technikversuch und ein Vergleich gegen das optimierte Streamlit-System auf dem Zielrechner. Falls dessen Ergebnisse nicht eindeutig für den Wechsel sprechen, die in Phase B bestätigte Nutzerführung zunächst in Streamlit umsetzen.

Damit liegen Designrichtung und technischer Entscheid sauber auseinander. Der Nutzer hat B als Einstieg und A für neue Recherchen abgenommen. Das ist keine Freigabe, den aktiven Anwendungsstack umzustellen.

## Vergleich

| Kriterium | Streamlit optimieren | React und FastAPI | Stand des Nachweises |
|---|---|---|---|
| Passung zur bestätigten Navigation | Recherchen-Einstieg und direkte Kontextübergabe mit UI-State umsetzbar. Native Widgets und Streamlit-Reruns sind bestehende Rahmenbedingungen. | Getrennte Listen-, Profil- und Aufgabenansichten frei komponierbar. Auswahl und URL-/Browserzustand müssen bewusst geplant werden. | Codepfade geprüft. Browserprototypen aus Phase B sind simulationsbasiert. |
| Projektbestand | Bestehende Seiten und App-State vorhanden. Der Wechsel von Streamlit Widgets verlangt Regressionstests. | Python-Dienste und Storage können genutzt werden. UI-Module sind stark an Streamlit gebunden und müssen ersetzt werden. | Statische Abhängigkeitsprüfung durchgeführt. |
| Hintergrundarbeit | Der Importer läuft als Thread und hängt am Streamlit-Prozess. Der Browser kann sich lösen, während der Thread weiterarbeitet. | API und Worker können klare Status- und Steuerbefehle anbieten. Prozessende, Sperren und manueller Neustart müssen gleichwertig abgesichert werden. | Bestehender Vertrag gelesen. Neuer Worker nicht implementiert. |
| Tabellen | Streamlit-Datentabelle vorhanden. Eigene Zeilenaktionen und seitliche Details sind begrenzt gestaltbar. | Filter, feste Kopfzeile und Detailpanel individuell umsetzbar. Zugänglichkeit und Tabellenleistung müssen getestet werden. | Nur Prototypentwurf. |
| Installationsaufwand | Keine zusätzliche Laufzeit über bestehenden Python- und Streamlit-Start. | Entwicklung benötigt Node-Tooling. Ein gebautes Frontend kann grundsätzlich statisch im lokalen Python-Prozess ausgeliefert werden, Zielinstallationen und Bundlegrössen sind zu prüfen. | Node 24 vorhanden, keine Frontend-Pakete vorhanden. |
| Laufzeit auf dem Zielgerät | Streamlit ist Teil der aktuellen Python-Installation. | Node könnte beim Zielgerät entfallen, falls nur gebaute statische Assets und die Python-API mitgeliefert werden. | Noch nicht praktisch belegt. |
| Wartung und Aktualisierung | Eine Python-Umgebung und ein serverseitig gerendertes UI. Einschränkungen bei Interaktionen bleiben. | Zwei Build-Ökosysteme, Versionsbindung zwischen Frontend und API, zusätzliche lokale HTTP-Schnittstelle. Grössere Freiheit beim Produktdesign. | Aufwand qualitativ eingeschätzt. Kein Aufwandsvergleich gemessen. |
| Alternative NiceGUI | — | Python-basiertes Komponentenmodell kann Streamlit-UI-Bindung verringern. Browserfreiheit und konkrete Zustands-/Testbarkeit sind dennoch zu prüfen. | Nicht installiert, kein Prototyp. |
| Alternative PySide6 | — | Klassisches natives Fenster, umfangreiche Desktop-Integration. Verlangt UI-Neuentwicklung, plattformspezifische Paketierung und Qt-Lizenzprüfung. | Nicht installiert, kein Prototyp. |
| Alternative Tauri | — | Kann später ein eigenes Fenster um ein Web-Frontend ergänzen. Fügt Rust- und Packaging-Aufwand hinzu. | Für Phase C nicht priorisiert. |

## Abhängigkeits- und Wiederverwendungsprüfung

| Bestand | Beobachtung | Voraussetzung für die Wiederverwendung |
|---|---|---|
| services/importer.py, sources.py, request_control.py | Registerlogik ist ausserhalb von UI-Modulen organisiert. | API muss jeden Registeraufruf durch request_control.send ausführen. Nur bewusst ausgelöste Aktionen zählen oder importieren. |
| services/ai.py, assessment_rules.py, assessment_validation.py, openai_api.py | Anbieter- und Regelverarbeitung sitzt in Service-Modulen. Ein Teil greift auf globale Prozesssperren und Core-Speicher zu. | API-Aktionen prüfen Profil-, Daten-, Modell- und Auswahlversion unmittelbar vor Start. Keine Browseraktion startet Inferenz automatisch. |
| storage/core.py, sqlite_store.py, journal.py | SQLite ist aktiv. core.jobs() liefert virtuelle Handles, die Streamlit-kompatibel gehalten werden. | API verwendet IDs und Speicherzugriffsschicht statt virtuelle Dateipfade. Transaktionen und Datenschema bleiben unverändert, bis eine getrennte Freigabe eine Änderung zulässt. |
| services/excel_export.py, ui/ui_export.py | XLSX-Erzeugung beruht auf vorhandener Service- und UI-Schicht. | API erzeugt Download aus einem konsistenten Snapshot mit sechs Spalten und Formelschutz. Antwort benennt Teilstand und Exportart. |
| ui/ui_worker.py | Thread, Stop-Event und Lock leben im Prozesscache des Streamlit-Servers. | API braucht einen Prozess-lokalen Auftragmanager mit nur einer Instanz pro Datenordner. Neustart setzt keinen Auftrag automatisch fort. |
| ui/ui_sidebar.py, ui_wizard.py, ui_assessment.py, ui_results.py | Streamlit-Widgets, Session-State, Fragmente und Reruns sind UI-spezifisch. | Verhalten fachlich aus den bestätigten Nutzerwegen neu modellieren und über Schnittstellen testen. Keine direkte Übernahme der UI-Schicht. |
| design/wizard_layout.py, visual_system.py, sizing.py | Branding und Designwerte sind teilweise wiederverwendbar. Layout-CSS bindet an Streamlit-DOM-Selektoren. | Farb-, Abstands- und Typografiewerte als Spezifikation nutzen. Browserkomponenten im gewählten Framework neu umsetzen. |
| Credential- und Plattformzugriff | Windows Credential Manager, macOS Keychain und Linux Secret Service sind als Plattformregeln umgesetzt. | Schlüssel ausschliesslich serverseitig über bestehende Backends abrufen. Keine Zugangsdaten im API-Status, HTML, Local Storage oder Browserlogs. |
| app.py und Startskripte | Streamlit bindet auf 127.0.0.1 und startet nach SQLite-Prüfung. | Ein alternativer Server erhält Loopback, Nutzungsstatistik-Abschaltung, sichere Datenmigration und plattformspezifische Skripte. |

**Wiederverwendung bedeutet hier Services und Datenzugriff einzeln zu prüfen.** Eine uneingeschränkte Kompatibilität oder Kostenersparnis durch unveränderte Übernahme ist nicht nachgewiesen.

## API- und Prozessentwurf für den isolierten Versuch

Noch keine implementierten Endpunkte. Vorgeschlagene lokale API-Formen:

| Aufgabe | Beispielroute | Steuerung |
|---|---|---|
| Status und sichtbare Daten | GET /api/researches, GET /api/researches/{id}, GET /api/profiles, GET /api/researches/{id}/results | Beobachtende Abfragen dürfen aktualisiert werden. Keine Nebenwirkung. |
| Zählen | POST /api/research-counts | Nur Klick löst Zählung aus. Validierte amtliche Gemeinde-IDs, Rechtsformen und Abrufkonfiguration. |
| Auftrag starten | POST /api/researches | Einmalige Bestätigung; Server prüft Suchsignatur, Umfang und laufende Instanz. Antwort liefert ID und Zustand. |
| Pause oder Fortsetzung | POST /api/researches/{id}/pause, /resume | Bewusste Aktionen. Resume prüft vorhandenen Zustand und startet genau einmal. |
| Bewertung starten | POST /api/researches/{id}/assessments | Idempotenzkennung pro Bestätigung. Prüfung von Profilversion, Datenrevision, Anbieter und Kandidatenumfang. OpenAI nur bis zum bestehenden Limit. |
| Export | GET /api/researches/{id}/export und Profilvariante | Serverseitiger Snapshot; Datei als Stream mit präzisem, nicht vertraulichem Dateinamen. |

Zum Browser-Schutz gleiche Herkunft für API und statische Assets, Loopback-Bindung, strikte zulässige Hosts, Originprüfung bei schreibenden Routen und CSRF-Schutz. Browserdaten enthalten keine Credentials. JSON-Eingaben begrenzen, Textausgaben als Text darstellen, keine fremden Registertexte als HTML rendern. Eine zweite App-Instanz muss den gleichen Datenordner zuverlässig sperren. Ein API-Token im Frontend ist kein Secret-Schutz. Die genaue Sicherheitsumsetzung braucht einen eigenen Testlauf.

## Messbarer Benchmark, jetzt ausführbar

Python 3.11.2 mit synthetischen Datensätzen. core.rows() lief siebenmal je Datenmenge. Berichtet wird die Medianzeit für die Aufbereitung aller Ergebniszeilen. Die Proben liefen im selben Prozess ohne Streamlit, Profil, XLSX und Browser.

| Datensätze | Ausgabezeilen | Median der Zeilenaufbereitung |
|---:|---:|---:|
| 100 | 100 | 0,04 ms |
| 1’000 | 1’000 | 0,47 ms |
| 10’000 | 10’000 | 5,87 ms |

Diese Messung charakterisiert nur den vorhandenen Python-Aufbereitungsschritt. Sie belegt keine Tabellen-, SQLite-, Netz-, UI-, Export- oder Latenzleistung. Wegen fehlender Stack-Abhängigkeiten ist kein fairer Vergleich zwischen Streamlit und React/FastAPI durchgeführt. Insbesondere keine Startzeit, Renderzeit, Filterreaktion, Leerlaufabfragen, Speicherverwendung oder XLSX-Erzeugung behaupten.

## Umgebung und reproduzierbare Einschränkungen

| Prüfschritt | Ergebnis |
|---|---|
| Repository und Git-Historie | git rev-parse --show-toplevel findet in /workspace kein Git-Repository. Commit und Historienvergleich nicht möglich. Keine Initialisierung vorgenommen. |
| Python | /usr/bin/python3, Python 3.11.2. Die .venv enthält laut Verzeichnisstruktur eine Windows-Umgebung und ist hier nicht benutzbar. |
| Python-Module | fastapi, uvicorn, streamlit, pytest, httpx, openpyxl, pandas, requests, keyring, pydantic, starlette fehlen im verfügbaren Python. |
| Node und Frontend | Node 24.24.0 vorhanden. react, vite, typescript, tailwindcss und playwright fehlen. |
| Browser / Test | Kein verwendbarer Browser und keine Playwright-/Puppeteer-Bibliothek verfügbar. Tests und visuelle Prüfung nicht ausgeführt. |
| Paketinstallation | Nicht ausgeführt. AGENTS.md führt Installationen als eigene Freigabe. Die Phase-C-Freigabe wird hier gemäss dieser Grenze ausgelegt. |
| Externe Kommunikation | Keine echten LINDAS-, Zefix-, Ollama- oder OpenAI-Aufrufe. |

## Entscheidungsvorschlag

**React/FastAPI als bevorzugten Nachweiskandidaten weiterführen, aber noch keine Migration entscheiden.** Der Hauptgrund ist die in Phase B bestätigte Arbeitsweise mit Recherche-Wiedereinstieg, direktem Kontextübergang, langen Ergebnislisten und Organisationseinzelansicht. Diese Oberflächen lassen sich mit React gezielt zusammensetzen. Die vorhandene Python-Service- und Storage-Schicht könnte nach API-Entkopplung nutzbar bleiben.

**Streamlit bleibt ein ernsthafter Vergleichskandidat.** Die Daten- und Service-Schichten sind bereits ausgelagert. Es wäre möglich, zuerst die bestätigten Journey-Korrekturen in der vorhandenen Anwendung zu testen. Ein neues Frontend verursacht zwei Toolchains und eine sicherheitskritische lokale API. Der erwartete Wartungs- oder Produktivitätsvorteil ist bisher nicht gemessen.

### Freigabe, die für den nächsten Nachweis erforderlich ist

Für den geforderten Ende-zu-Ende-Versuch fehlen die Laufzeitpakete. Das Arbeitspaket erlaubt den Versuch nach Freigabe, während die allgemeinen Projektregeln Installation und Setup separat freigeben lassen. Bitte bestätige, ob ich **isolierte Projektabhängigkeiten** für FastAPI, Uvicorn, React/Vite, Streamlit, pytest, XLSX und Playwright installieren darf, ausschliesslich in einem separaten Arbeitsbereich. Danach kann ich einen synthetischen, offline arbeitenden Pfad Gemeinden → manuelle Quellantwort → Pause/Fortsetzung → Ergebnisliste → XLSX für beide Ansätze implementieren und messen. Die Hauptanwendung und produktiven Datenordner bleiben davon unberührt.

## Nächster Schritt nach Freigabe

1. In einem separaten work/-Projekt mit Testdaten und blockiertem externem Netzwerk beide Stacks starten.
2. Den gleichen Ablauf, leere und fehlerhafte Zustände, Neuaufruf, Doppelstart, Prozessende, Exportinhalt und Tabellenfilter prüfen.
3. Die in Paket 44 definierten Datensatzgrössen und Wiederholungen unter identischen Hardwarebedingungen messen.
4. Ergebnisse, Rohmesswerte, Installationsschritte, Risiken und die Empfehlung abgeben. Erst danach den Wechsel des Produkt-Frontends entscheiden.

## Ergänzung nach Installationsfreigabe

Der Nutzer hat die Installation der benötigten Werkzeuge freigegeben. Ich habe ein isoliertes Python-Environment unter work/phasec/.venv und ein lokales React/Vite-Projekt unter work/phasec/react erstellt. Installierte Versionen zum Prüfzeitpunkt sind FastAPI 0.168.0, Uvicorn 0.56.0, Streamlit 1.68.0, pytest 9.2.0, openpyxl 3.1.5, requests 2.34.2, Playwright 1.66.0, React 19.2.4, Vite 8.4.2 und TypeScript 5.9.3. Die Dateien liegen unter work/phasec und ersetzen keine Projektabhängigkeit in requirements.txt.

Der isolierte Durchstich verwendet eine rein synthetische 10’000-Zeilen-SQLite-In-Memory-Tabelle. FastAPI bietet Lesen, lokale Suchanfrage, Eingabeprüfung der Zählung und manuellen Start, Pause, Fortsetzung sowie einen XLSX-Beispielexport mit sechs Überschriften. React zeigt einen neuen Recherchepfad mit Gemeinde, Rechtsform, manueller Zählung, Limit, explizitem Start und das Auftragsdetail mit Suchfeld, Pause, Fortsetzung und Export. Die Registerantworten sind fest simuliert. Es gibt keinen Aufruf an LINDAS, Zefix oder ein KI-Modell. Diese Probe speichert keine Fundspace-Daten und hat keinen Zugang zum produktiven Datenordner.

### Ausgeführte Prüfungen

- Vite-Produktionsbuild erfolgreich. Gebündeltes JavaScript 223,76 kB, gzip 70,00 kB. Das ist Buildgrösse, keine Ladezeit.
- Vier API-Tests erfolgreich. Ungültige Zähl-/Startparameter, Suchbegrenzung, Datenmenge, XLSX-Spalten und -Zeilen, Start, doppelte Fortsetzung, Pause und abgewiesener fremder Origin wurden geprüft.
- Vorhandene Projekttests zusammen mit den API-Tests ausgeführt. **379 bestanden, 2 fehlgeschlagen in 69,45 s.** Einer erwartet ein älteres Bewertungsblatt ohne zwei aktuell vorhandene Spalten «Anbieter» und «Modell». Der andere ruft bei beschädigtem SQLite-Stand einen Legacy-Testhelper auf, der versucht, JSON zu laden. Beide Fehler liegen in bestehenden Tests; ich habe die Anwendung nicht geändert, um sie zu umgehen. Sie müssen fachlich/technisch gegen die aktuelle Schema- und Teststrategie geprüft werden.
- Playwright Chromium und Headless Shell wurden in den Nutzer-Cache geladen. Chromium startet nicht, weil der Host die gemeinsam genutzte Systembibliothek libnspr4 nicht hat. Der Versuch, sie über Playwright-Systemabhängigkeiten einzurichten, scheiterte an fehlender Berechtigung für Systempakete. Die React-Interaktion im echten Browser wurde deshalb nicht ausgeführt. Selenium-/DOM-Emulatoren wurden nicht als Browserabnahme gewertet.
- Kein vollständiger Streamlit-Serververgleich, kein React-Browservergleich, kein End-to-End-Fünfschrittpfad, kein Leistungsbenchmark der Server/Tabellen/Exporte auf 100, 1’000 und 10’000 echten gespeicherten Zeilen. Der frühe rows()-Mikrobenchmark bleibt die einzige Laufzeitmessung.

### Sicherheits- und Qualitätsgrenze des Durchstichs

Dieser Code ist ein kurzlebiger Technikversuch, kein Produktionsserver. Er erfüllt die spätere Sicherheitsabnahme noch nicht. Die In-Memory-Tabelle wird nicht aus Fundspace-Services gespeist, der Startpfad ist ein Beispielzustand und keine durable Auftragssteuerung. Die Origin-Prüfung ist ein einfaches Muster, ersetzt keinen vollständigen Host-/CSRF-Schutz. Der Workerzustand ist pro Prozess und nicht abgestimmt. Der XLSX-Endpunkt exportiert eine einzelne Beispielzeile. Es fehlen authentisierte API-Aktionen, belastbare Idempotenz, sichere Mehrinstanzsperre, komplette manuelle Fortsetzung und echter Plattformstart. Diese Punkte sind Voraussetzung, bevor der Entwurf als Implementierungsbasis dienen könnte.

### Angepasster Entscheid

Die verfügbaren Funde rechtfertigen **einen begrenzten technischen Spike**, aber **keinen Wechselentscheid**. React/Vite lieferte einen kleinen statischen Build und das API-Grundgerüst arbeitet offline. Die Browserprüfung und der gleichwertige Streamlit-Vergleich fehlen. Der nächste sinnvolle Schritt wäre, die beiden Fehlschläge des vorhandenen Testbestands zu klären und unter einer Umgebung mit installierbaren Browserbibliotheken je Frontend den gleichen isolierten Nutzerweg sowie die gleiche Datensatzgrösse zu messen. Dafür ist eine Umgebung mit Administratorrechten für Chromium-Bibliotheken erforderlich. Ein lokales Git-Repository existiert nun, enthält jedoch nur den erstmalig eingebrachten Projektstand und keine rekonstruierte frühere Commit-Historie.

## Nachprüfung der zwei Testfehler

Beide Fehlschläge stammten aus Erwartungen in der Regressionstestsuite, die nicht mehr zum aktuellen Vertrag passten. Der aktuelle Export schreibt «Anbieter» und «Profiltext-Prüfsumme» zusätzlich in das technische Bewertungsblatt. Der Exportcode und das vereinbarte Modell waren damit konsistent; der Test erwartete noch die 13 Spalten des älteren Formats. Die beschädigte JSON-Datei gehört zu einer ausdrücklich historischen Legacy-Fixture. Der Importer kann diesen beschädigten Arbeitsstand nicht laden und bricht mit ValueError ab, bevor er etwas überschreibt. Das bewahrte Fail-closed-Verhalten war korrekt; die Testzeile verlangte fälschlich eine stille Rückkehr.

Ich habe ausschliesslich diese beiden Testverträge aktualisiert. Der Test des technischen Bewertungsblatts erwartet jetzt alle 15 aktuellen Spalten. Der Legacy-Test erwartet den Fehler auch beim Importaufruf und prüft anschliessend, dass die beschädigte Datei unverändert ist.

**Nachprüfung:** kompletter Lauf aus tests/ und work/phasec/test_api.py, 381 Tests bestanden in 67,09 Sekunden. Echte HTTP-Übertragungen bleiben durch die bestehende Testsuite blockiert. Der React-Produktionsbuild war erfolgreich. Die Chromium-Browserprobe bleibt durch fehlendes libnspr4 blockiert. Für die Installation über apt fehlen dieser Umgebung Rechte auf /var/lib/apt/lists/partial. Der bestehende Full-Stack-Browservergleich ist damit weiter offen.

**Checkpoint:** lokaler Git-Commit nach Prüfung der beiden Testkorrekturen folgt separat; keine Veröffentlichung und kein Push.
