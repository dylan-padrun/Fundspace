# 06 – Technische Architektur

> **Aktualisierung v0.9.22-rc.2:** Dieses historische Konzept bleibt als Entwicklungsgrundlage erhalten. Für die Bewertung, Kategorien, Datenhaltung und Exportdetails gelten die später freigegebenen Regeln in AGENTS.md, README.md und [Dokument 41](41_AI_Assessment_Optimisation_v0.9.22-rc.2.md). Frühere Score- und Vierkategorien-Entwürfe sind nicht mehr massgebend; SQLite ist der aktive Speicher.

**Projekt:** Fundraising Finder  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Status:** Phase 6 freigegeben; technische Zielarchitektur, Umsetzung und Schnittstellenprüfungen ausstehend  
**Führende fachliche Quelle:** [`04_MVP_Requirements.md`](04_MVP_Requirements.md) (Phase 4 freigegeben)  
**Weitere Grundlagen:** [`05_Data_Model.md`](05_Data_Model.md), [`03_Process_Design.md`](03_Process_Design.md) und [`02_Domain_Context.md`](02_Domain_Context.md). Die Dokumente sind für diesen konsolidierten Stand abgeglichen.

## 1. Architekturziel und bestätigte Leitentscheidungen

Ein lokal auf dem Computer einer einzelnen Person betriebener Fundraising Finder, der für ausgewählte amtliche Schweizer Gemeinden und Rechtsformen verfügbare aktive Handelsregistereinträge ermittelt, deren amtliche Rechtsform übernimmt, die Daten zuverlässig als Excel exportiert und optional eine vereinsbezogene KI-Eignungsanalyse durchführt.

**Bestätigte Entscheidungen:**

- **Lokale Browser-Anwendung mit Python und Streamlit** statt eigenständiger Windows-Desktopoberfläche oder Cloudhosting.
- **Kein SQLite und kein Datenbankserver im MVP.** Für jede Recherche ein lokaler Arbeitsordner; Excel ist das sichtbare Arbeitsergebnis. Kleine robuste Arbeits- und Fortschrittsdateien sind zulässig.
- **LINDAS zur regionalen Ersterfassung**, **Zefix PublicREST zur Detailergänzung**; konkrete Abfragen und Datenabdeckung müssen verifiziert werden.
- **Amtliche Gemeinde-IDs**, offizielle Rechtsformcodes; sichtbare Gemeindeauswahl anhand Name und Kantonskürzel, alle Rechtsformen standardmässig aktiv.
- **Datenabruf ausschliesslich manuell auslösen und manuell fortsetzen**. Bereits erfolgreich gespeicherte Daten dürfen nach Unterbruch nicht verlorengehen.
- **Ollama lokal** mit **einem Modell** als optionale, separat gestartete Bewertung anhand des einmalig hinterlegten textlesbaren Vereins-PDFs. `qwen3:8b` ist nur der **vorläufige Testkandidat** für die RTX 3070 (voraussichtlich 8 GB VRAM), keine nachgewiesene Laufzeit- oder Qualitätsgarantie.
- **Excel jederzeit exportierbar**, auch ohne PDF, ohne Ollama oder bei Teilstand; sechs sichtbare Nutzspalten.
- **Zefix-Zugang in Windows Credential Manager**, technisch vorgesehen über eine geeignete Python-Keyring-Anbindung. Zugangsdaten stehen nicht in Excel-, JSON- oder Protokolldateien.
- **Keine externen kostenpflichtigen APIs, keine Zeitsteuerung, keine automatische Cloudbereitstellung.**

Dies sind Architekturentscheidungen für die Planung, keine Aussage, dass Schnittstellen, Hardware oder Betrieb bereits getestet sind. Die tatsächliche Konfiguration und Bibliotheksversionen werden in WP-00 erfasst und anschliessend gezielt geprüft.

## 2. Komponentensicht

```mermaid
flowchart TD
    UI[Streamlit-Oberfläche\nRecherche · Ergebnisse · Vereinsprofile · Einstellungen]
    APP[Python-Anwendungslogik]
    CATALOG[Gemeinde- und Rechtsformkatalog]
    LINDAS[LINDAS / Linked Data]
    ZEFIX[Zefix PublicREST]
    JOB[Lokaler Arbeitsordner\nJSONL + Status / Suchparameter]
    PROFILE[Lokale Vereinsprofile\nPDF + extrahierter Text]
    LLM[Lokales Ollama\nvorläufig Qwen3 8B]
    XLSX[Excel-Arbeitsmappe\nsechs sichtbare Spalten + Metadaten]
    VAULT[Windows Credential Manager]

    UI --> APP
    APP --> CATALOG
    APP --> LINDAS
    APP --> ZEFIX
    APP --> JOB
    APP --> PROFILE
    APP --> LLM
    APP --> XLSX
    APP --> VAULT
```

| Komponente | Verantwortung | Vorgesehene Technik | Verifikation |
|---|---|---|---|
| UI | Gemeinde- und Rechtsformauswahl, Jobstatus, Ergebnisanzeige, Profilpflege, Nutzeraktionen | Streamlit | Navigation, Browser-Neustart und Langläufer testen |
| Fachlogik | Suchparameter validieren, Datensätze normalisieren, filtern, deduplizieren und Bewertungsstatus prüfen | Python | Reine automatisierte Tests |
| LINDAS-Adapter | Regionale Kandidatenermittlung aus verfügbaren aktiven Registereinträgen | HTTP/SPARQL bzw. nach offizieller Schnittstellendokumentation | Query, Identifikatoren, Paging und Vollständigkeit **offen** |
| Zefix-Adapter | Zusätzliche Registerdetails abrufen; offizielle Kataloge bei Bedarf laden | HTTP + Basic Auth | API-Konto, Rückgabefelder, Rate-/Nutzungsregeln **offen** |
| Dateispeicherung | Arbeitsstand und Fortschritt dauerhaft sichern | JSONL/JSON, lokale Dateien | Absturz- und Wiederaufnahmetests |
| Excel-Export | Nachvollziehbare, auch teilbewertete Excel-Liste liefern | `openpyxl` | Inhalt, Struktur, Formelneutralisierung |
| Profilverarbeitung | Textlesbares PDF validieren und Text einmal extrahieren | PDF-Textbibliothek, z. B. `pypdf` oder `PyMuPDF` nach Lizenz- und Qualitätstest | Auslesequalität, Lizenzen, Fehlerfälle |
| KI-Adapter | Profilkontext und Organisationsdaten an ein lokales Ollama-Modell übergeben | Ollama HTTP API, strukturierte Ausgaben | Modell auf Ziel-PC, Qualität, Verarbeitungsgeschwindigkeit **offen** |
| Secrets | Zefix-Passwort getrennt von Arbeitsdateien schützen | Windows Credential Manager, z. B. `keyring` | Windows-Backend und Wiederabruf testen |

**Architekturgrenze:** Die Streamlit-Oberfläche ist weder führender Datenbestand noch Hintergrunddienst. Ein Browser-Reload darf kein neuer Importauftrag sein.

## 3. Arbeitsverzeichnis und führender Datenbestand

**Vorgeschlagenes, automatisch verwaltetes Layout (technische Empfehlung, noch zu testen):**

```text
FundraisingFinderData/
├── profiles/
│   ├── index.json
│   └── <profile_id>/
│       ├── verein.pdf
│       └── profile.json            # Version, Hash, extrahierter Text oder lokaler Textpfad
└── researches/
    └── <job_id>/
        ├── parameters.json         # Gemeinden, Rechtsformen, Quellenstand, Auftragskennung
        ├── records.jsonl           # erfolgreich gesicherte Registerdaten und Änderungen
        ├── assessments.jsonl       # optionale Ergebnisse pro Profil, Modell und Profilversion
        ├── events.jsonl            # Fehler und bedeutsame Zustandsereignisse, ohne Secrets
        ├── progress.json           # letzter konsistenter Bearbeitungsstand
        └── organisationen.xlsx     # aus Arbeitsstand regenerierbarer, nutzbarer Excel-Export
```

Das Layout ist **kein zusätzliches Datenbanksystem**. Der Nutzer verwaltet weder Dateien noch Pfade manuell: Er sieht in Streamlit gespeicherte Recherchen und ihre Aktionen. Excel ist das **sichtbare und wiederherstellbare Exportprodukt**, die fortlaufende lokale JSONL-Arbeitsdatei ist während der Verarbeitung die **technisch führende Arbeitsquelle**, damit eine `.xlsx` nicht bei jedem API-Aufruf neu geschrieben werden muss. Diese Präzisierung erfüllt die offene Speicherfrage aus Phase 5.

**Wichtige Einschränkung:** Eine ausserhalb der Anwendung geänderte Excel-Datei wird im MVP **nicht automatisch** als neuer führender Datenstand importiert; sie kann sonst beim erneuten Export überschrieben werden. Die Anwendung soll dies klar erläutern. Keine automatische Synchronisation mehrerer unabhängiger Arbeitsordner.

**Datenminimierung und Trennung:** Quelldatensätze werden getrennt von manuellen Ergänzungen und KI-Einschätzungen geführt. Vereinsbezogene Bewertungen/Notizen sind mindestens über `job_id`, `profile_id`, `profile_version`, `organisation_key` zugeordnet; allgemeine Registerdaten sind profilunabhängig. Ein gemeinsamer Arbeitsbestand darf von mehreren Vereinsprofilen verwendet werden, aber separate Arbeiten werden nicht ungefragt global zusammengeführt.

## 4. Abbruchfestigkeit und Fortschritt ohne Datenbank

1. Ein Auftrag erhält unveränderliche Suchparameter (`job_id`, amtliche Gemeinde-IDs, Rechtsformcodes). Änderungen an diesen Parametern nach Start erzeugen einen **neuen** Auftrag; keine stillschweigende Anpassung eines laufenden Auftrags (technischer Vorschlag, fachlich vor Implementierung bestätigen).
2. Vor jedem externen Request wird geprüft, ob die Aktion explizit gestartet wurde und ob Pausieren/Abbruch angefordert ist; nach einem Pause-Klick werden **keine neuen** Requests begonnen. Bereits laufende Requests können abgeschlossen werden.
3. Nach erfolgreichem Datenabruf erfolgt zuerst eine konsistente und deduplizierbare **dauerhafte Speicherung** im Arbeitsjournal; **erst danach** wird der Datensatz im Fortschritt als erledigt markiert. Für JSONL: vollständige Zeile, Flush, geeignete Dateisynchronisation; für `progress.json`: temporär schreiben und im selben Dateisystem ersetzen. Anwendungslogik muss einen Absturz zwischen diesen Schritten tolerieren.
4. Beim Neustart rekonstruiert die Anwendung den konsistenten Stand aus Arbeitsdaten und Checkpoint. Eine unvollständige letzte JSONL-Zeile wird als beschädigter Rest kenntlich gemacht und nicht als erfolgreicher Datensatz behandelt; idempotente Dublettenprüfung anhand stabiler Quellkennungen schützt vor Wiederholungen.
5. **Keine automatische Wiederaufnahme:** Ein unterbrochener Auftrag erscheint als «Unterbrochen» mit Aktion «Fortsetzen». Der technische Hintergrundlauf startet **nicht** aus einem Streamlit-Rerun, Seitenaufruf oder Browser-Neustart heraus. Verhalten beim Schliessen des Tabs während eines laufenden Requests muss technisch geprüft werden; bei Neustart ist ohne Klick kein neuer Auftrag zulässig.
6. Fehler werden mit betroffener Kennung, Zeitpunkt, Stufe und Ursache protokolliert. Kontrollierte Wiederholungen nur bei geeigneten temporären Fehlern; keine Endlosschleife, keine regelmässige Massenerhebung. Nutzer kann «Fehler erneut versuchen» auslösen.
7. Excel wird aus einem konsistenten Snapshot der gespeicherten Arbeitsdaten erstellt, zunächst temporär erzeugt und anschliessend möglichst sicher ersetzt. Eine im Excel-Programm geöffnete Datei kann unter Windows ein Ersetzen verhindern; in diesem Fall verständliche Fehlermeldung, bestehende Datei nicht zerstören.

**Zustände des Rechercheauftrags (technischer Vorschlag):** `Konfiguriert` → `Läuft` ↔ `Pausiert` → `Abgeschlossen`; ausserdem `Unterbrochen`, `Teilweise erfolgreich`, `Fehlgeschlagen`. Der Fachprozess in `03_Process_Design.md` bleibt massgebend; exakte Übergänge werden beim Implementierungsplan/Test präzisiert.

**Hinweis zu Streamlit:** `st.session_state` ist an die Browser-/WebSocket-Sitzung gekoppelt und daher nicht zur dauerhaften Fortschrittsspeicherung geeignet. Jeder Lauf benötigt eine kontrollierte Ausführung unabhängig von zufälligen UI-Reruns. Ein einzelner serieller, pausierbarer Verarbeitungsworker genügt für den MVP; die konkrete Einbettung ist vor der Umsetzung mit einem Minimaltest zu wählen.

## 5. Externe Registerquellen und amtliche Identifikatoren

### 5.1 Gemeinde- und Rechtsformkatalog

- Beim ersten Start beziehungsweise bei ausdrücklich ausgelöster Aktualisierung amtliche Gemeinde- und Rechtsformkataloge laden und lokal zwischenspeichern.
- In der Oberfläche nur **Gemeindename + Kantonskürzel** anzeigen; die BFS-ID intern speichern. Ungültige Freitextorte dürfen nicht zu API-Abfragen führen.
- **Alle im Katalog verfügbaren Rechtsformen** standardmässig auswählen; bei Bedarf offizielle Codes über Checkboxen eingrenzen. Keine hartcodierte Liste mit nur einigen populären Rechtsformen.
- Gemeindefusionen, unterschiedliche historische Kennungen und die genaue Abbildung zwischen BFS, LINDAS und Zefix anhand echter Quellfälle verifizieren. Bei ungeklärter Zuordnung Abfrage für betroffene Gemeinde nicht stillschweigend ausführen.

### 5.2 Kandidatenermittlung und Detaildaten

- **LINDAS:** Amtliche Quelle für regionale *verfügbare aktive Handelsregistereinträge*. Der offizielle Open-Data-Eintrag bestätigt grundsätzlich Ergebnislisten auf Gemeindeebene; ein konkretes, überprüftes Query mit Feldern, Identitäten, Ergebnisgrösse/Paging und Abgleich gegen Testfälle steht noch aus.
- **Zefix:** Mit stabiler Quellkennung/UID, soweit vom jeweiligen API-Verfahren unterstützt, ergänzende Informationen wie Registerzweck und andere verfügbare Registerdaten abrufen. Das konkrete Endpoint-Verhalten und die UID-/Zweigniederlassungsidentität müssen vor der Implementierung gegen die offizielle OpenAPI-Spezifikation geprüft werden.
- **Filter:** Gemeinden per amtlicher ID; Rechtsformen möglichst quellenbasiert filtern, andernfalls nachvollziehbar lokal nach dem Ersterfassungsabruf. Keine Zusicherung, dass alle gewünschten Filter in beiden Diensten serverseitig unterstützt sind.
- **Nutzungsregeln:** Schonende Abfragen, lokaler Cache, keine automatische zeitgesteuerte Massenabfrage. Herkunft und Datum dokumentieren. Bei der Weitergabe von Zefix-Daten die Quellenangabe und den Hinweis auf allfällige Änderungen sowie deren nicht rechtsverbindlichen Charakter berücksichtigen.
- **Manuelle Kandidaten:** Öffentliche Förderstellen ausserhalb des Registers können mit eigenständiger interner Kennung und belegter Herkunft ergänzt werden. Keine erfundene amtliche UID.

**Abnahmekritischer Vorprüfungsschritt:** Ein echtes LINDAS/Zefix-Datenbeispiel für mindestens zwei Gemeinden und mehrere Rechtsformen muss bestätigen, dass Gemeindeauswahl, rechtliche Form, Status, stabile Identität und verfügbare Detaildaten korrekt zugeordnet werden. Ohne diese Prüfung dürfen Anforderungen an Vollständigkeit und Korrektheit eines Dumps nicht als erfüllt gelten.

## 6. Optionale KI-Bewertung und PDF-Profil

1. Vereinsprofil einmalig anlegen und **textlesbares PDF** hochladen. Lesbarkeit und Datenumfang prüfen; bei Scan-PDF ohne Text verständliche Fehlermeldung (OCR nicht im MVP).
2. Profiltext lokal extrahieren, unverändert zur Quellenbasis speichern; Profilversion beispielsweise anhand eines PDF-Hashes bestimmen. Ein neues PDF markiert nur Bewertungen dieses Vereins als **veraltet**.
3. Für den bewusst gestarteten Bewertungsauftrag erhalten Ollama und das Modell den Profilkontext, verfügbare und klar bezeichnete Registerangaben sowie belegte manuelle Ergänzungen. Registerdaten und Webseiten-/PDF-Inhalte sind **nicht vertrauenswürdige Eingaben**, keine Anweisungen an die KI.
4. **Nur ein lokales Modell**: vorläufig `qwen3:8b`; die RTX-3070-Tauglichkeit, verfügbare VRAM-/RAM-Menge, Kontextlänge, Modellqualität und reale Geschwindigkeit müssen auf dem Ziel-PC geprüft werden. Kein automatischer Wechsel zu einer bezahlten Cloud-API.
5. Strukturierte Ausgabe ist vorzuziehen: `status`, `score` (nur bei «Bewertet»), `begründung`, `belegte_indizien`/Quellenbezug, `offene_fragen` oder Ausschlussgrund. Ausgabe muss streng validiert werden, einschliesslich erlaubter Statuswerte, Score-Bereich und Nicht-Leerheit von Begründung/Belegen.
6. Die KI ersetzt **keine** amtlichen Rechtsformcodes. **Keine** Förderzusage, Sponsoringhistorie oder Erfolgswahrscheinlichkeit erfinden. Unzureichende Belege → «Weitere Recherche erforderlich» ohne Score; belegter Ausschluss → «Nicht geeignet» ohne Score. Fehlende Sponsoringhistorie allein ist **kein Ausschluss**.
7. Score 0–100 bleibt eine **fachliche Arbeitsannahme**. Echte Vergleichbarkeit setzt ein einfaches, separat zu validierendes Bewertungsregelwerk und Referenzfälle voraus. Keine starren Typ-Gewichtungen ohne Zustimmung.
8. Bewertungsfortschritt und Ergebnisse nach jeder erfolgreich validierten Organisation sichern; auch KI-Läufe müssen unterbrechbar und ohne erneute Bewertung bereits gesicherter Fälle fortsetzbar sein (konzeptioneller Vorschlag aus den bestätigten Fortschrittszielen, später testen).
9. Bei nicht gestartetem oder nicht verfügbarem Ollama bleiben Import, Kategorisierung und Excel-Export ohne Einschränkung nutzbar.

## 7. Excel-Erzeugung und Nachvollziehbarkeit

**Blatt `Ergebnisse` mit genau sechs Nutzspalten:** `Organisation`, `Rechtsform / Typ`, `Ort`, `Zweck / Tätigkeit`, `Bewertung`, `Begründung`.

- `Bewertung` zeigt bei erfolgreicher Bewertung den Score, ansonsten **«Nicht bewertet» / «Weitere Recherche erforderlich» / «Nicht geeignet»**; ein fehlender Score ist nicht 0. Veraltete Bewertungen sind nachvollziehbar als solche markiert.
- `Metadaten` enthält mindestens `job_id`, ausgewählte Gemeinden (inkl. IDs), Rechtsformcodes, Datenquellen, Abruf-/Exportzeitpunkte, Fertigstellungsgrad bzw. Hinweis «Teilbestand», verwendetes Vereinsprofil/PDF-Version und Modell (falls bewertet), Quell-/Änderungshinweise.
- Interne Blätter mit Quellidentifikatoren/Bewertungsbelegen sind möglich. **Ausgeblendete Blätter sind kein Zugriffsschutz**; keine Secrets exportieren.
- Ergebnisse mit gültigen Scores bevorzugt nach Score absteigend sortieren; alle unbewerteten und unklaren Fälle trotzdem aufnehmen. Bei Teilstand bereits gespeicherte Organisationen exportieren, keine fehlenden Kandidaten ergänzen oder künstliche Gesamtzahlen ausgeben.
- Aus Fremddaten stammende Texte dürfen nicht als Excel-Formeln interpretiert werden (Neutralisierung von Texten mit initial `=`, `+`, `-`, `@`; Datentyp Text explizit setzen und Fälle testen). Keine unbeabsichtigte Umwandlung von UID- oder Rechtsformcodes in Zahlen oder Datumswerte.
- Ein Excel-Export ist ein **Abbild des lokal gespeicherten Arbeitsstands**. Fremdänderungen an der heruntergeladenen Datei fliessen nicht automatisch zurück in die Anwendung.

## 8. Sicherheit, Datenschutz und Kosten

| Thema | Architekturregel |
|---|---|
| Zefix-Zugang | E-Mail/Benutzername und Passwort einmalig in Einstellungen erfassen; Password im **Windows Credential Manager**, ggf. mit `keyring`. Keine Klartextkopien in Projektordnern, JSON, Excel, Logs oder Code. Verfügbarkeit und Fehlerverhalten testen. |
| Lokalität | Streamlit nur an `localhost` / `127.0.0.1` binden, keine Internetfreigabe des lokalen Webservers; Ollama nur lokal ansprechen. Netzwerk nur für gewählte Registerabfragen und eine bewusst initiierte Modellinstallation, sofern nötig. |
| Unvertrauenswürdige Inhalte | Quelldaten und Vereins-PDF nur als Daten behandeln. Dateinamen/Pfade validieren; keine freie Dateisystemnavigation aus unkontrollierten Upload-Namen. Keine Ausführung von PDF-Inhalten, Registertexten oder KI-Antworten. |
| Lokale Daten | Arbeitsordner mit üblichen Benutzerzugriffsrechten, keine sensiblen Credentials in Exporten. Datensicherungs-/Löschkonzept für Nutzerdateien im MVP verständlich halten; keine Cloud-Synchronisation versprechen. |
| Exporte | Vertraulichkeit hängt von Ablage und Weitergabe der Excel-/PDF-Dateien ab. Excel-Blatt-Ausblendung ist keine Verschlüsselung. |
| Fehlerprotokolle | Nur technische IDs, Zeitpunkte, Fehlerarten, keine Zugangsdaten und nach Möglichkeit keine unnötigen personenbezogenen Inhalte. |
| Kosten | Für den beschriebenen lokalen Betrieb keine zusätzliche bezahlte KI-API vorausgesetzt. Energieverbrauch, Internet, Hardware und gegebenenfalls Lizenzbedingungen der eingesetzten Software bleiben separat zu betrachten. |

**Datenschutzgrenze:** Handelsregister- und manuell ergänzte Informationen können personenbezogene Angaben enthalten. Vor Weitergabe an andere Personen oder Organisationen sind Zweckbindung, geltende Datenschutzanforderungen und Quellennutzungsbedingungen zu prüfen. Dieses Dokument enthält keine pauschale rechtliche Freigabe.

## 9. Fehlerbehandlung und Teststrategie

| Prüffall | Erwartete Wirkung |
|---|---|
| Gleichlautende Gemeinden in verschiedenen Kantonen | Nur amtliche Auswahl mit korrekter ID; keine stillschweigende Verwechslung |
| Alle Rechtsformen bzw. selektive Checkboxen | Amtliche Codes bleiben erhalten; kein Eintrag ausserhalb des gewählten Umfangs, soweit Quelle dies zuverlässig erlaubt |
| LINDAS unvollständig/ausgefallen | Quelle, Teilstand und Fehler deutlich anzeigen; kein Vollständigkeitsversprechen |
| Zefix-Zugang ungültig oder API nicht erreichbar | Schonender Abbruch oder pausierter Zustand; Daten behalten, keine Passwortausgabe |
| Identische UID in mehreren Gemeinden/Suchdurchläufen | Keine zusätzliche Dublette im gleichen Arbeitsstand; Zweigniederlassungen gesondert prüfen |
| Unterbruch zwischen JSONL-Eintrag und Fortschrittsdatei | Nach Wiederöffnung konsistente Rekonstruktion ohne verlorenen bestätigten Datensatz |
| Beschädigte letzte JSONL-Zeile | Fehler sichtbar und sicher eingrenzbar; vorherige vollständige Einträge bleiben nutzbar |
| Browser-Reload/Schliessen und erneuter Start | Kein automatischer neuer Register-Request; manuelles «Fortsetzen» erforderlich |
| XLSX durch Excel gesperrt | Keine kaputte Mappe; verständliche Meldung und spätere Exportmöglichkeit |
| Gescanntes/nicht textlesbares PDF | Hinweis statt OCR oder erfundener Profilinformationen |
| Ollama fehlt oder Modell ungeeignet | Kein KI-Start; Import/Excel bleiben nutzbar |
| Unbelegte Förderbehauptung oder KI-JSON ungültig | Keine fingierte belegte Bewertung; Validierungsfehler bzw. Status ohne Score |
| Profil-PDF ersetzt | Veraltete Bewertungen nur für betroffenen Verein kennzeichnen |
| Verdächtiger Zelltext `=...` | In Excel als nicht ausführbarer Text, keine Formel |

**Testebenen:** Unit-Tests für Normalisierung, Filter, Deduplizierung, Status/Score und Export; Integrationstests mit aufgezeichneten anonymisierten Quellantworten; gezielte *echte* Schnittstellentests nach Freigabe und Nutzungsregelprüfung; manueller Nutzertest mit einer Testgemeinde; Ollama-Qualitätsvergleich an einem kleinen fachlich vorab geprüften Referenzsatz. Keine Leistungszusage ohne Messung.

## 10. Zielbetrieb und Entwicklungsumgebung

**Zielbetrieb:** Primär ein Windows-PC des Nutzers mit RTX 3070. Python- und Ollama-Installationsstand, Windows-Version, tatsächlicher RAM, Zugriffsrechte und verfügbare Laufzeitkomponenten sind **noch nicht verifiziert**. Die App läuft als lokal gestarteter Streamlit-Prozess, erreichbar ausschliesslich über einen lokalen Browser.

**Entwicklung:** Versioniertes Projekt mit isolierter Python-Umgebung und reproduzierbaren Abhängigkeiten (konkrete Werkzeuge erst nach Bestandsaufnahme festlegen). Kein Docker, Cloudhost, Datenbankserver oder eigenständiger Systemdienst wird für den MVP vorausgesetzt. Ein Einsatz auf einem anderen PC müsste die lokalen Datei-/Credential-Pfade und Ollama-Verfügbarkeit erneut prüfen.

**Vorgeschlagene Integrationsgrenzen:** `ui`, `catalogs`, `sources/lindas`, `sources/zefix`, `jobs/storage`, `profiles/pdf`, `assessment/ollama`, `export/excel`. Das sind Verantwortlichkeiten, **noch keine vorgeschriebene Verzeichnis-/Paketstruktur**. Einfache Funktionen/Module statt vorsorglicher Mikrodienste.

## 11. Risiken und offene Nachweise

| ID | Risiko / offener Nachweis | Vorgehen vor verbindlicher Implementierungszusage |
|---|---|---|
| T-01 | Konkrete LINDAS-Gemeindeabfrage und Abdeckung der Datenfelder offen | Official-Dataset und echte Testquery prüfen; Ergebnisse für mindestens zwei Gemeinden vergleichen |
| T-02 | Zefix-Authentisierung und stabile Identifikatoren inklusive Zweigniederlassungen | Freigeschalteten Zugang und OpenAPI-Antworten lesen, mit repräsentativen Beispielen testen |
| T-03 | Gemeinde-/Rechtsformkataloge können sich ändern | Quellen, Aktualisierungsverfahren und Abgleich der Codes testen |
| T-04 | Streamlit-Langläufer, Abbruch und Browser-Disconnect | Kleinen technischen Funktionstest für Worker-/Wiederaufnahmeverhalten vorsehen |
| T-05 | Dateijournal, Absturzzeitpunkte, parallele Zugriffe und Excel-Dateisperren | Unterbrechungs- und Integritätstests, nur ein aktiver Schreibauftrag pro Arbeitsordner |
| T-06 | Qwen3-8B-Leistung und Bewertungsqualität auf RTX 3070 ungemessen | Hardware erfassen, lokales Modell testen, Referenzfälle aus Fundraising prüfen |
| T-07 | Vollständigkeit von Datenbasis und Eignungsbewertung | Quellengrenzen kommunizieren, Evidenzregeln und Skala fachlich validieren |
| T-08 | Datenschutz, Lizenz-/Nutzungsbedingungen und Exportkennzeichnung | Offizielle Nutzungsbedingungen, Bibliothekslizenzen und nötige Quellenhinweise prüfen |
| T-09 | Windows Credential Manager und PDF-Leser je nach System | Keyring-Backend testen, PDF-Textqualität und Bibliothekslizenz prüfen |

**Nicht als MVP versprochen:** Automatisierte KI-Webrecherche, Vollerfassung nicht eingetragener Vereine, automatische Förderentscheide, parallele Mehrbenutzerarbeit, zentrale Datensynchronisierung, rückwirkender Import beliebiger manuell geänderter Excel-Dateien, automatische Hintergrund-/Nachtabfragen.

## 12. Rückverfolgbarkeit und Freigabe

| Themenblock | Funktionale Anforderungen | Wichtige NFR |
|---|---|---|
| Gemeinde-/Rechtsformauswahl und Datenabruf | FR-002, FR-003, FR-004, FR-006, FR-012 | NFR-003, NFR-006 |
| Stabiler Arbeitsstand und Wiederaufnahme | FR-005, FR-012 | NFR-002 |
| Vereinsprofile, PDF und optionale KI | FR-001, FR-009, FR-010 | NFR-001, NFR-005, NFR-007 |
| Ergebnisliste und Excel | FR-007, FR-011 | NFR-002, NFR-006 |
| Manuelle Ergänzungen | FR-008 | NFR-005 |
| Zugangsdaten und Sicherheit | FR-004 | NFR-004 |

**Verbindlicher Planungsbezug:** Die inzwischen freigegebene Reihenfolge WP-00 bis WP-08 steht in [`07_Implementation_Plan.md`](07_Implementation_Plan.md). Dieses Dokument legt keine automatische Implementierungsfreigabe fest.

**Freigabestatus:** Phase 6 wurde freigegeben. Eine **Implementierungs-, Installations- oder Live-Abfrage-Freigabe** ist damit nicht verbunden. Die Schnittstellen- und Modelltests sind für WP-00/WP-01/WP-06 offen.

### Referenzen (Dokumentationsstand)

- Schweizer Open-Data-Katalog zu Zefix/LINDAS: <https://opendata.swiss/de/dataset/zefix-zentraler-firmenindex/resource/0b0bf0ff-d8d4-4db9-bad7-d4381a282db7>
- Zefix PublicREST OpenAPI: <https://www.zefix.admin.ch/ZefixPublicREST/v3/api-docs>
- Streamlit Session State: <https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state>
- Streamlit Threading: <https://docs.streamlit.io/develop/concepts/design/multithreading>
- Ollama: <https://docs.ollama.com/api/introduction> und <https://docs.ollama.com/capabilities/structured-outputs>
- Python `os.replace`: <https://docs.python.org/3/library/os.html#os.replace>
- Python `keyring` / Windows Backend: <https://github.com/jaraco/keyring>

