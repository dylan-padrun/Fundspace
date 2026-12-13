# 07 – Implementierungsplan (ohne Implementierungsfreigabe)

**Projekt:** Fundraising Finder  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Status:** Phase 7 freigegeben; Plan für spätere gesondert freizugebende Implementierung  
**Führende fachliche Grundlage:** [`04_MVP_Requirements.md`](04_MVP_Requirements.md) (FR-001 bis FR-012, AK-001 bis AK-016, NFR-001 bis NFR-007, BR-001 bis BR-009)  
**Technische Grundlagen:** [`05_Data_Model.md`](05_Data_Model.md), [`06_Technical_Architecture.md`](06_Technical_Architecture.md). Bei Widersprüchen gilt die freigegebene Anforderungsspezifikation; Konflikte werden vor Codeänderungen geklärt.

## 1. Ziel und Grenzen

Dieser Plan ordnet die **spätere, separat zu beauftragende** Entwicklung des MVP in überschaubare, einzeln überprüfbare Arbeitspakete. Er ist **keine Erlaubnis zur Programmierung, Installation, Live-Abfrage oder Systemänderung**. Die Coding-KI bzw. das Entwicklungswerkzeug steht noch nicht fest. Zusätzliche bezahlte APIs oder Abonnements sind nicht vorgesehen.

**Zielbild:** Eine lokale Python-/Streamlit-Anwendung auf einem Windows-PC: amtliche Gemeinden und Rechtsformen auswählen; verfügbare aktive Registereinträge kontrolliert über LINDAS und Zefix beziehen; Daten pro Recherche in lokalen Arbeits-/Fortschrittsdateien sicher speichern; jederzeit als Excel mit sechs Nutzspalten exportieren; optional eine KI-Eignungsbewertung mit einem lokalen Ollama-Modell anhand eines Vereins-PDFs ausführen. **Keine SQLite-Datenbank.**

Die Reihenfolge ist fachlich bestätigt: **WP-00 bis WP-08**. Jedem Paket geht eine konkrete Nutzerfreigabe voraus. Ein früher nutzbarer Datenimport samt Excel-Export hat Vorrang vor der KI-Integration.

## 2. Vorgehen und Freigaberegeln für jedes Paket

1. **Lesen:** Anforderungen, aktuelle Dateien, vorhandenen Code und Arbeitsstand sichten; technische Voraussetzungen und Risiken nennen.
2. **Planen:** Kleine, konkrete Änderungen samt betroffenen Dateien, Abhängigkeiten und Tests vorschlagen.
3. **Freigabe einholen:** Ohne ausdrückliche Bestätigung keine Umsetzung des Pakets. WP-00 bleibt vollständig lesend.
4. **Umsetzen:** Nur den bestätigten Umfang bearbeiten; keine ungefragten Installationen, Dienste, Git-Pushes, Deployments, Datenlöschungen oder produktiven Massenabfragen.
5. **Tatsächlich prüfen:** Tests oder manuelle Prüfschritte durchführen, echte Ergebnisse von noch nicht ausgeführten Tests unterscheiden; Fehler dokumentieren.
6. **Review und Checkpoint:** Nach Umsetzung und Tests einen technischen Git-Checkpoint erstellen; zur Benutzerabnahme einen RC-Tag setzen; finalen Tag erst nach ausdrücklicher Abnahme setzen. Verbindlicher Ablauf gemäss `docs/11_Git_Workflow.md`.

Kein Paket gilt allein aufgrund einer Codeerzeugung oder plausibler Ausgaben als erledigt. Wenn die Datenquellen oder die lokale KI nicht wie erwartet funktionieren, wird der nächste Schritt **nicht stillschweigend** auf eine kostenpflichtige API oder alternative Quelle umgestellt.

## 3. Arbeitspakete

### WP-00 – Entwicklungsumgebung lesend erfassen

- **Ziel:** Reale Entwicklungs- und Zielumgebung verstehen, ohne etwas zu verändern.
- **Umfang:** Windows-Version/Host, Laufzeit und Python-Verfügbarkeit, IDE, virtuelle Umgebungen/Paketmanager, Git, Schreibrechte, Arbeitsverzeichnisse, Browser, Netzwerkrichtlinien, RTX 3070 (VRAM), RAM, Ollama-Verfügbarkeit, Zefix-Zugangstatus und Möglichkeiten des später gewählten Coding-Werkzeugs erfassen. Falls ein Container oder eine Remote-Umgebung beteiligt ist, Host-/Containergrenzen festhalten.
- **Abhängigkeit:** Keine.
- **Anforderungen:** NFR-001, NFR-004, NFR-007; Architekturabschnitte 8–11.
- **Prüfung:** Verfügbare Werkzeuge nur lesend abfragen; fehlende Voraussetzungen und geplante Installationsorte dokumentieren.
- **Abnahme:** Kurzbericht mit Ist-Bestand, konkretem Setup-Vorschlag, offenen Berechtigungen und explizit **noch nicht** vorgenommenen Änderungen.
- **Sicherheitsgrenze:** Keine Installationen, keine Anpassung von PATH/Shell/Registry, keine Container-/Volume-Änderung, keine Zugangsdaten auslesen oder übertragen, kein Repository initialisieren, keine Anmeldung für den Nutzer durchführen.

### WP-01 – Amtliche Quellen, Kataloge und Datenidentität verifizieren

- **Ziel:** Vor der Anwendungsentwicklung beweisen, dass der vorgesehene regionale Import technisch tragfähig ist.
- **Umfang:** Offizielle LINDAS-Datensatzbeschreibung und Abfrageschnittstelle untersuchen; gezielte Abfragen für mindestens zwei politisch eindeutig identifizierte Testgemeinden entwerfen und **erst nach gesonderter Zustimmung** mit geringem Anfrageumfang ausführen. Gemeinde-ID-/BFS-Zuordnung, Rechtsformcodes, Aktivstatus, Ergebniszählung, mögliche Pagination/Grenzwerte und UID-Verknüpfung prüfen. Zefix OpenAPI, Authentisierung, Detailfelder (einschliesslich Zweck), Zweigniederlassungen, Quellenhinweise und Nutzungsbedingungen prüfen.
- **Abhängigkeit:** WP-00; erforderlicher Zefix-Zugang und Freigabe für echte Testabfragen.
- **Anforderungen:** FR-002, FR-003, FR-004, FR-006, FR-012; AK-001 bis AK-005; BR-001, BR-008, BR-009; NFR-003.
- **Prüfung:** Tatsächliche dokumentierte Rückgabefelder, Identifier und Grenzfälle mit kleinen reproduzierbaren Beispieldatensätzen belegen; mit offiziellen Angaben plausibilisieren, ohne unbegründete Vollständigkeitsgarantie.
- **Abnahme:** Schriftlicher *Go/No-Go*-Befund für LINDAS → Zefix; bestätigte Feldabbildung, Quellen- und Nutzungsbedingungen, bekannte Abdeckungslücken und nötigenfalls ein **gesondert freizugebender** Anpassungsvorschlag.
- **Sperre:** Wenn die Gemeindeabfrage, Identität oder zulässige Nutzung nicht verifiziert sind, keine scheinbar vollständige Importfunktion als erledigt deklarieren.

### WP-02 – Robuste dateibasierte Speicherung

- **Ziel:** Recherchen ohne Datenbank sicher aufbauen, speichern und wiederaufnehmen können.
- **Umfang:** Pro Recherche ein Arbeitsordner; unveränderliche Suchparameter, konsistente JSONL-Arbeitsdaten und Status/Checkpoint-Dateien; stabile Quellidentitäten, deduplizierbare Updates, getrennte Herkunft amtlich/manuell/KI; atomare bzw. absturztolerante Schreibvorgänge; kontrollierte Fehler- und Ereignisprotokolle; keine Geheimnisse in Arbeitsdateien.
- **Abhängigkeit:** WP-00 und geklärte Identitäts-/Feldgrundlagen aus WP-01.
- **Anforderungen:** FR-005, FR-006, FR-012; AK-005, AK-006, AK-015; NFR-002, NFR-004.
- **Prüfung:** Tests für doppelten Datensatz, Absturz zwischen Datensatz und Fortschrittsmarker, unvollständige letzte JSONL-Zeile, beschädigten Checkpoint, sichere Wiederherstellung und erneute Öffnung; nur ein aktiver Schreibprozess pro Arbeitsordner.
- **Abnahme:** Ein künstlich unterbrochener Testauftrag lässt sich rekonstruieren und bleibt ohne bewussten Klick inaktiv; bestätigte Datensätze gehen nicht verloren.

### WP-03 – Schlanke lokale Streamlit-Oberfläche

- **Ziel:** Verständliche Bedienung ohne Handelsregister- oder Programmierwissen.
- **Umfang:** Vier Bereiche «Recherche», «Ergebnisse», «Vereinsprofile», «Einstellungen»; offizielle Gemeinde-Suchauswahl mit Name/Kanton und versteckter amtlicher Kennung; alle Rechtsformen standardmässig ausgewählt, optionale Checkboxen; Parameterübersicht, explizite Start-/Pause-/Fortsetzen-Aktionen; Auftragsstatus aus WP-02 anzeigen.
- **Abhängigkeit:** WP-01 (Kataloge), WP-02 (Auftragszustände).
- **Anforderungen:** FR-002, FR-003, FR-005, FR-007; AK-001 bis AK-003, AK-006; NFR-006, NFR-007.
- **Prüfung:** Mehrere Gemeinden wählen/entfernen, mehrdeutige und ungültige Eingaben, leere Rechtsformauswahl, unveränderte Parameter nach Start, Reload/Browser-Neustart ohne neuen Auftrag.
- **Abnahme:** Eine nichttechnische Person kann eine gültige Recherche konfigurieren; ohne bestätigten Start erfolgen keine Registerabfragen.

### WP-04 – Registerimport LINDAS → Zefix

- **Ziel:** Verfügbare aktive Registereinträge der gewählten Region mit nachvollziehbarer Herkunft erfassen.
- **Umfang:** Kandidaten gemäss in WP-01 verifiziertem LINDAS-Verfahren ermitteln; mit offiziellen Gemeinde-/Rechtsformcodes filtern; optionale Zefix-Detaildaten kontrolliert ergänzen; UID/Quell-ID sowie Zweigniederlassungen korrekt behandeln; schonende Requests, begrenzte Wiederholungen, Fortschritt und Teilfehler über WP-02 sichern. Vorhandene Daten anzeigen und nur nach Nutzeraktion aktualisieren.
- **Abhängigkeit:** WP-01 bis WP-03; Authentisierung nur über freigegebenen lokalen Windows-Credential-Mechanismus.
- **Anforderungen:** FR-004 bis FR-007, FR-012; AK-004 bis AK-006, AK-015; NFR-002, NFR-003, NFR-004.
- **Prüfung:** Erst aufgezeichnete/anonymisierte API-Beispiele; danach kontrollierte echte Testgemeinde mit freigegebenem Zugang. Ausfall, ungültige Zugangsdaten, wiederholte UID, Zweigniederlassung und teilweiser Abruf testen; keine unbekannte Trefferzahl als Prozent-Vollständigkeit ausgeben.
- **Abnahme:** Gespeicherter, nach Gemeinden/Rechtsformen nachvollziehbarer Registerbestand mit korrekt protokollierten Teilfehlern und manueller Wiederaufnahme. Kein unbewiesenes Versprechen, alle existierenden Organisationen einer Region zu erfassen.

### WP-05 – Excel-Export und erster nutzbarer Durchstich

- **Ziel:** **Erster eigenständig brauchbarer MVP-Stand – ohne PDF und ohne KI.**
- **Umfang:** `openpyxl`-Export eines konsistenten Snapshots mit genau sechs sichtbaren Nutzspalten: **Organisation; Rechtsform / Typ; Ort; Zweck / Tätigkeit; Bewertung; Begründung**. Ohne KI «Nicht bewertet» und kein numerischer Score. Suchparameter, Abrufstand, Quellen und Teilbestandsstatus in einem Informationsblatt dokumentieren. Textfelder als Text behandeln; Excel-Formeleinschleusung verhindern; vorhandene Exportdatei bei Schreibfehlern nicht zerstören.
- **Abhängigkeit:** WP-02 bis WP-04.
- **Anforderungen:** FR-007, FR-011; AK-011 bis AK-013; BR-006, BR-007; NFR-002, NFR-006.
- **Prüfung:** XLSX programmgesteuert wieder öffnen und Spalten/Reihen, Formate, Status und Herkunft prüfen; Fall mit Teilimport, Nullwerten, UID als Text, `=...`/`+...`/`-...`/`@...` und unter Windows gesperrter Datei testen.
- **Abnahme:** Nutzer kann nach realem kleinen Testimport ohne Vereinsprofil eine korrekt gekennzeichnete, öffnungsfähige Excel-Datei herunterladen. **Meilenstein 1.**

### WP-06 – Vereins-PDF und optionale Ollama-Bewertung

- **Ziel:** Organisationen im Kontext des jeweils ausgewählten Vereins begründet einschätzen lassen, ohne Datenimport oder Export davon abhängig zu machen.
- **Umfang:** Vereinsprofile anlegen/wechseln, textlesbares PDF lokal speichern und auslesen, Profilversion bei Änderung erfassen; Ollama-Verfügbarkeit sowie Modell prüfen; zunächst **ein** lokales Modell als Testkandidat (z. B. `qwen3:8b`), strukturierte Ausgaben und Validierung der vier Statuswerte. KI-Lauf nur auf ausdrücklichen Klick für alle oder ausgewählte Einträge. Ergebnisse je Organisation × Verein × Profilversion mit Quellen und Modellangabe speichern, bei veränderter Grundlage als veraltet markieren.
- **Abhängigkeit:** WP-02, WP-03, WP-05 und geklärte Modell-/PDF-Bibliotheksvoraussetzungen. Eingrenzung der Bewertungsregeln und **Qualitätsfreigabe** sind vor einer verbindlichen Score-Einführung nötig.
- **Anforderungen:** FR-001, FR-009, FR-010, FR-011; AK-007 bis AK-010, AK-012, AK-016; BR-002 bis BR-005; NFR-001, NFR-005, NFR-007.
- **Prüfung:** PDF mit/ohne Text, PDF-Ersatz, zwei unterschiedliche Vereinsprofile, Modell nicht vorhanden, ungültiges KI-JSON, unbelegte Sponsoringbehauptung, kein Score bei fehlender Evidenz; kleines manuell geprüftes Referenzset verschiedener Rechtsformen; Laufzeit/Qualität auf tatsächlicher RTX 3070 messen.
- **Abnahme:** Nur bei belegbarer Grundlage und bestandener Ergebnisvalidierung erscheinen bewertete Kandidaten; sonst Status ohne Score. Ohne Ollama bleiben Import und Export nutzbar. **Meilenstein 2**, vorbehaltlich Qualitätstest.

### WP-07 – Manuelle Ergänzungen und Quellenbezüge

- **Ziel:** Nicht oder unvollständig in Registerdaten enthaltene Förderstellen erfassen, ohne amtliche Originalinformationen zu verfälschen.
- **Umfang:** Öffentliche Förderstellen als manuelle Datensätze, allgemeine Zusatzinformationen mit Quellenangabe und vereinsbezogene Notizen getrennt erfassen; Anzeige und Excel-Ausgabe im bestehenden Arbeitsstand; Abgrenzung zu Registeridentitäten und Erhalt bei Aktualisierungen.
- **Abhängigkeit:** WP-02, WP-03, WP-05; Profiltrennung aus WP-06 soweit vereinsspezifische Angaben genutzt werden.
- **Anforderungen:** FR-008, FR-007, FR-011, FR-012; AK-014, AK-015; BR-006; NFR-005.
- **Prüfung:** Manuelle kantonale Förderstelle mit Quelle erfassen, als manuell erkennen, exportieren, Registerdaten aktualisieren und erhaltene Ergänzung prüfen; Notizen zwischen zwei Vereinen nicht vermischen.
- **Abnahme:** Manuelle und amtliche Einträge erscheinen gemeinsam, aber hinsichtlich Herkunft eindeutig unterscheidbar.

### WP-08 – End-to-End-Abnahme, Sicherheit und Stabilisierung

- **Ziel:** MVP gegen die bestätigten Anforderungen prüfen und verbleibende Risiken sichtbar machen.
- **Umfang:** Gesamt-Durchstich mit mindestens zwei Testgemeinden und alternativer Rechtsformauswahl; Unterbrechen/Fortsetzen, Wiederholung, PDF-Wechsel, Teilbewertung, Excel-Teilstand und manuelle Förderstelle; Windows-Credential-Manager prüfen, Logs/Exporte auf Secrets untersuchen, lokale Bindung an Loopback prüfen, Nutzungslizenzen/Quellenhinweise und Datenqualität dokumentieren.
- **Abhängigkeit:** WP-00 bis WP-07 erfolgreich überprüft; freigegebene reale Testdaten und Ollama-Testsetup.
- **Anforderungen:** FR-001 bis FR-012; AK-001 bis AK-016; NFR-001 bis NFR-007; BR-001 bis BR-009.
- **Prüfung:** Automatisierte Tests vollständig ausführen, dazu manueller fachlicher Abnahmedurchstich; tatsächliche Ergebnisse, offene Fehler und bekannte Grenzen offen festhalten; keine festen Laufzeiten oder Modellqualität ohne Messungen behaupten.
- **Abnahme:** Nutzer bestätigt den vollständig nachvollziehbaren Daten- und Bewertungslauf. Blockierende Mängel sind gelöst oder ausdrücklich als offener Blocker dokumentiert; keine vorzeitige Produktivfreigabe. **MVP-Abnahme.**

## 4. Meilensteine und Abhängigkeiten

```mermaid
flowchart LR
    A[WP-00 Umgebung] --> B[WP-01 Datenquellen]
    B --> C[WP-02 Speicherung]
    C --> D[WP-03 Oberfläche]
    D --> E[WP-04 Import]
    E --> F[WP-05 Excel: Meilenstein 1]
    F --> G[WP-06 PDF und Ollama: Meilenstein 2]
    G --> H[WP-07 Ergänzungen]
    H --> I[WP-08 Gesamtabnahme]
```

Die Darstellung zeigt die **bevorzugte Freigabereihenfolge**. Teile wie isolierte Tests oder UI-Skizzen könnten später parallel entwickelt werden, benötigen aber weiterhin eine gesonderte Freigabe. Keine Paketfreigabe impliziert die nächste.

**Meilenstein 1 (nach WP-05):** Recherchieren, speichern, unterbrechen/fortsetzen und **unbewertet** exportieren ist nutzbar.  
**Meilenstein 2 (nach WP-06):** Vereins-PDF und **optionale lokale KI-Bewertung** ergänzen das bestehende Produkt.  
**MVP-Abnahme (WP-08):** Quelle, Funktion, Datenintegrität, Sicherheit und Bewertungsqualität sind anhand ausgeführter Tests geprüft.

## 5. Offene Nachweise und Stop-Kriterien

| Thema | Vor welchem Paket zu klären? | Konsequenz, wenn unklar |
|---|---|---|
| LINDAS-Gemeindeabfrage, Datenabdeckung, amtliche Gemeinde-/Rechtsformcodes | WP-01 / vor WP-04 | Kein ungeprüfter regionaler Vollimport; Lösungskorrektur gesondert freigeben |
| Zefix-Konto, API-Nutzungsbedingungen, Kennungen, Branch-/UID-Fälle | WP-01 / vor Live-Test WP-04 | Nur lokal simulieren; keine produktiven Detailabfragen |
| Ziel-PC, RAM, Python, Rechte, Git und Entwicklungswerkzeug | WP-00 | Fehlende Voraussetzungen melden statt ungefragt installieren |
| Sichere JSONL-/Checkpoint-Schreibvorgänge, Browser-Neustart | WP-02 / vor WP-04 | Keine längeren produktiven Imports, bis Wiederaufnahme nachweisbar funktioniert |
| Excel-Formelsicherheit, Quellennennung, Teilbestandskennzeichnung | WP-05 | Kein Export als abgenommen deklarieren |
| PDF-Lesbarkeit, Modellqualität, Score-/Evidenzregel, RTX-3070-Eignung | WP-06 | KI-Bewertung nicht als zuverlässig oder freigegeben ausweisen; unbewerteter Export bleibt möglich |
| Lokale Secrets-Speicherung, Datenschutz und rechtliche Nutzungsbedingungen | Vor Live-Nutzung / WP-08 | Keine Freigabe für reale Nutzung ohne ausreichende Prüfung |

**Offene fachliche Spezifikation:** Eine 0–100-Skala ist vorgeschlagen, aber ihre Beurteilungslogik und Vergleichbarkeit über Rechtsformen noch nicht fachlich validiert. Eine Coding-KI darf daraus **keine frei erfundenen festen Gewichtungen** ableiten. Ebenso ist nicht nachgewiesen, dass LINDAS den gewünschten regionalen Dump vollständig abbildet. Das sind explizite Prüf- und gegebenenfalls Entscheidungsaufträge, keine als gelöst geltenden Anforderungen.

## 6. Definition of Done und menschliche Abnahme

Für jedes WP gilt: abgegrenzter Umfang umgesetzt; relevante FR/AK nachweisbar geprüft; Tests mit echten Ausführungsergebnissen dokumentiert; Datenherkunft, Risiken und offene Punkte benannt; kein unerlaubter externer Dienst, keine neuen Kosten, keine ungefragten Systemänderungen; Änderung vom Nutzer geprüft; technischer Git-Checkpoint vor, finaler Versions-Tag erst nach Abnahme. Für WP-00 bedeutet «Done» ausschliesslich **lesender Bestandsaufnahmebericht**, keine Änderung.

**Für die gesamte MVP-Abnahme** sind mindestens folgende Prüffälle tatsächlich durchzuführen: AK-001 bis AK-016 aus der führenden Anforderungsspezifikation; zusätzliche Falltests für Formelneutralisierung, Geheimnisse im Export, Teilstand, beschädigte Arbeitsdatei, Offline-/API-Ausfall und voneinander unabhängige Vereinsprofile. Wo reale Schnittstellen/Testumgebung fehlen, bleibt der Fall als **nicht ausgeführt** offen.

## 7. Übergabe und nächste Konzeptionsschritte

Der Konzeptstand wurde aus den freigegebenen Phasen 1–8 konsolidiert. [`../AGENTS.md`](../AGENTS.md) enthält die Regeln für die spätere Coding-KI. Diese Dokumentation ist ein **implementierungsvorbereitender Arbeitsstand**, keine technische Nachweisführung und keine Freigabe für Live-API-Massenabfragen.

**Vor einem Entwicklungsstart** ist ein neues ausdrückliches Mandat erforderlich. Der erste spätere Auftrag betrifft **ausschliesslich WP-00 (lesende Bestandsaufnahme)**. Die Arbeitspakete WP-01 bis WP-08, Installationen, echte Quellenabfragen, Setup-Änderungen benötigen jeweils ihre festgelegte gesonderte Freigabe. Technische Git-Checkpoints innerhalb freigegebener Arbeitspakete folgen dem aktuellen Git-Workflow.

**Bewusst nicht enthalten:** Quellcode, Installationsbefehle als auszuführende Aufgaben, produktive API-Massenabfragen, verbindliche Zeit- oder Kostenzusagen, eine ausgewählte Coding-KI oder automatisch freigegebene Folgepakete.

