# 03 – Process Design

**Projekt:** Fundraising Finder  
**Dokumentstatus:** Phase 3 freigegeben; für das Gesamtpaket an den aktuellen MVP angeglichen  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Phase:** 3 – Process Design  
**Grundlagen:** [`01_Problem_Statement.md`](01_Problem_Statement.md), [`02_Domain_Context.md`](02_Domain_Context.md); für aktuellen MVP führend: [`04_MVP_Requirements.md`](04_MVP_Requirements.md)

## 1. Zweck und Geltungsbereich

Dieses Dokument beschreibt den heutigen Rechercheablauf (IST) und den gewünschten Arbeitsablauf (SOLL) des **Fundraising Finders**. Es legt insbesondere die manuell ausgelöste Recherche, die dauerhafte Fortschrittsspeicherung und die manuelle Wiederaufnahme fest. Die eigentliche Softwareimplementierung, die konkrete technische Persistenz und die endgültige Bewertungsformel sind **nicht** Gegenstand dieses Dokuments.

Der Fundraising Finder wird für **eine nutzende Person** konzipiert, die **mehrere dauerhaft gespeicherte Vereinsprofile** verwalten kann. **Die Zauberlaterne Rapperswil-Jona** ist der erste Anwendungsfall, aber nicht die einzige mögliche Organisation.

## 2. Rollen und beteiligte Systeme

| Beteiligter | Verantwortung |
|---|---|
| **Nutzende Person (Fundraising)** | Vereinsprofil pflegen, Recherche konfigurieren und bewusst starten bzw. fortsetzen, ergänzende Belege erfassen, Ergebnisse prüfen, Export auslösen, über Kontaktaufnahme entscheiden. |
| **Fundraising Finder** | Suchaufträge verwalten, verfügbare Registerdaten übernehmen, Zwischenergebnisse speichern, Dubletten vermeiden, Angaben und Bewertungen nachvollziehbar darstellen, Excel-Ausgabe erzeugen. |
| **LINDAS (Open-Data-Zugang)** | Für die geplante regionale Ersterfassung von Handelsregisterorganisationen; Datenumfang und Vollständigkeit müssen technisch geprüft werden. |
| **Zefix REST API** | Verfügbare Registerdetails zu ermittelten Organisationen liefern; keine Förderentscheidung treffen. |
| **Lokale KI (geplant: Ollama)** | Nach ausdrücklichem Nutzerstart profilbezogene Eignung auf Grundlage gespeicherter Informationen einschätzen; technischer Modelltest noch ausstehend. |
| **Ergänzende Informationsquellen** | Z. B. öffentlich verfügbare Förderbedingungen, Stiftungswebseiten, Jahresberichte; im MVP **manuell** erfasst und mit Quellenangaben versehen. |

**Abgrenzung:** Nicht zuverlässig über Registerquellen auffindbare öffentliche Förderstellen werden im MVP **manuell** erfasst. Eine automatische Vollerhebung öffentlicher Förderprogramme ist nicht vorgesehen.

## 3. IST-Prozess

1. Die Fundraising-verantwortliche Person definiert ein Einzugsgebiet.
2. Sie sucht einzelne Organisationen in Zefix beziehungsweise anderen Verzeichnissen.
3. Sie liest Register- und Zweckangaben und recherchiert gegebenenfalls weitere Förderinformationen.
4. Sie schätzt die Eignung im Kontext des Vereins selbst ein.
5. Sie übernimmt relevante Kandidaten manuell in eine Liste und priorisiert sie.
6. Sie entscheidet über mögliche Gesuche bzw. Kontakte; diese nachgelagerte Ansprache liegt **ausserhalb des MVP**.

**Hauptprobleme:** hohe Wiederholungsarbeit, uneinheitliche Nachvollziehbarkeit der Bewertungen, Gefahr doppelter Recherche und keine systematisch wiederverwendbaren Stammdaten für unterschiedliche Vereinsprofile.

## 4. SOLL-Prozess – Übersicht

```mermaid
flowchart TD
    A[Gemeinden und Rechtsformen auswählen] --> B[Sucheinstellungen prüfen]
    B --> C[Recherche manuell starten]
    C --> D[Kandidaten über LINDAS ermitteln, Details über Zefix ergänzen]
    D --> E[Registerdaten und Fortschritt speichern]
    E --> F{Recherche unterbrochen?}
    F -->|Ja| G[Unterbrechung anzeigen]
    G --> H{Manuell fortsetzen?}
    H -->|Ja| D
    H -->|Nein| I[Ergebnisliste gespeicherter Daten]
    F -->|Nein| I
    I --> J{Nutzeraktion}
    J -->|Excel exportieren| K[Excel mit allen vorhandenen Daten und Bewertungsstatus]
    J -->|KI-Bewertung starten| L[Ausgewählte oder alle Organisationen lokal prüfen]
    L --> M{Informationsgrundlage ausreichend?}
    M -->|Nein| N[Weitere Recherche erforderlich, ohne Score]
    M -->|Ja| O{Belegter Ausschluss?}
    O -->|Ja| P[Nicht geeignet, ohne Score]
    O -->|Nein| Q[Score und begründete Einschätzung]
    N --> I
    P --> I
    Q --> I
    I --> R[Belege manuell ergänzen]
    R --> I
```

Das Diagramm zeigt die fachlichen Hauptschritte, nicht die endgültige Benutzerführung. **Excel-Export und KI-Bewertung sind zwei unabhängige Nutzeraktionen** auf demselben gespeicherten Bestand. Ein Excel-Export ist auch ohne KI-Bewertung oder bei unterbrochener Recherche über die bis dahin gespeicherten Daten möglich, wobei der Datenstand erkennbar sein muss. Eine erneute KI-Prüfung nach manueller Ergänzung soll **keine neue Zefix-Abfrage erzwingen**, sofern die gespeicherten Registerdaten genügen.

## 5. SOLL-Prozess – Einzelschritte

### P-01: Vereinsprofil wählen und pflegen

- Für eine **KI-Bewertung** wählt die nutzende Person ein bestehendes Profil oder legt ein neues mit textlesbarem PDF an; für den reinen Datenabruf ist **kein Vereinsprofil und kein PDF erforderlich**.
- Mehrere Vereinsprofile bleiben über Sitzungen hinweg erhalten.
- Das gespeicherte PDF beschreibt Tätigkeitsbereiche, Zielgruppen, Förderbedürfnisse und regionale Ziele des Vereins. Wird es ersetzt, gelten die davon abhängigen Bewertungen als **veraltet**.
- Organisationsstammdaten werden profilübergreifend wiederverwendet; **Eignungsbewertungen sind stets profilbezogen**.

**Festgelegt:** Das PDF wird für KI-Bewertungen benötigt, nicht für den unbewerteten Export. Nur textlesbare PDFs sind im MVP vorgesehen; Einzelheiten der Extraktion und Dateiversionierung stehen in [`05_Data_Model.md`](05_Data_Model.md) und [`06_Technical_Architecture.md`](06_Technical_Architecture.md).

### P-02: Recherche konfigurieren

- Die nutzende Person wählt **eine oder mehrere gültige politische Gemeinden** aus einem amtlichen Katalog (Name und Kanton sichtbar, BFS-ID intern). Sie kann die gewünschten **offiziellen Rechtsformen** per Checkbox eingrenzen; standardmässig sind alle aktiv.
- Eine Recherche muss bewusst gestartet werden; beim Öffnen der Anwendung erfolgen **keine automatischen Massenabfragen**.
- Vor dem Start muss ersichtlich sein, dass die regionale Vollständigkeit aufgrund der aktuell dokumentierten Zefix-Namenssuche noch **nicht garantiert** werden kann.

**Technisch zu prüfen:** tatsächliche LINDAS-Filter, Gemeinde-ID-Zuordnung, Rechtsformcodes und Abdeckung in WP-01. Die fachliche Auswahl ist in [`04_MVP_Requirements.md`](04_MVP_Requirements.md) festgelegt.

### P-03: Kandidaten regional ermitteln und Registerdaten abrufen

- **Bestätigter Ansatz:** LINDAS dient der regionalen Ersterfassung, die Zefix REST API ergänzt verfügbare Registerdetails. Die tatsächliche Abdeckung und die Zuordnung der Datenfelder sind vor der Implementierung technisch zu verifizieren.
- Die Anwendung verarbeitet die Kandidaten kontrolliert und übernimmt die verfügbaren Originaldaten, insbesondere Identität, Rechtsform, Sitz, Status und Zweck.
- Bereits erfolgreich erfasste Registerdatensätze sollen nach Möglichkeit wiederverwendet werden.
- Die UID dient, soweit verfügbar, als zentrale Referenz zur Dublettenerkennung.
- Die Quelle der Daten und der Abrufzeitpunkt werden erkennbar dokumentiert.
- **Die Ersterfassung darf nicht als vollständig bezeichnet werden, solange ein vollständiges Suchverfahren nicht verifiziert ist.**

**Rahmenbedingung:** Laut Auskunft des Bundesamts für Justiz ist die API kostenlos; es gibt keine feste Abfrageobergrenze, regelmässige Massenabfragen sollen aber vermieden werden. Etwa 1'000 Abfragen sind eine bisherige Grössenannahme, **keine Freigabe oder technische Zielvorgabe**.

### P-04: Fortschritt dauerhaft sichern

- Der Fortschritt einer laufenden Recherche wird so gespeichert, dass bereits erfolgreich verarbeitete Organisationen nach einem Programm- oder Verbindungsunterbruch erhalten bleiben.
- Die Anwendung unterscheidet fachlich zwischen **erfolgreich bearbeiteten**, **noch ausstehenden** und **fehlgeschlagenen** Kandidaten.
- Nach einem unerwarteten Abbruch darf der Status nicht irrtümlich als «abgeschlossen» erscheinen.

**Bestätigt:** Unterbrochene Recherchen werden dauerhaft gespeichert.

### P-05: Pausieren und später manuell fortsetzen

- Eine unterbrochene Recherche wird beim erneuten Öffnen sichtbar angezeigt.
- Der Wiederanlauf erfolgt **ausschliesslich nach einem expliziten Klick auf «Recherche fortsetzen»**.
- Erfolgreich bearbeitete Kandidaten werden nicht grundlos erneut abgefragt; ausstehende und gegebenenfalls fehlgeschlagene Kandidaten können weiterverarbeitet werden.
- Der Kontext des ursprünglichen Auftrags (Vereinsprofil, Gebiet und Umfang) soll nachvollziehbar bleiben.

**Bestätigt:** Keine zeitgesteuerten Recherchen und **keine automatische Wiederaufnahme beim Öffnen der Anwendung**.

**Architekturregel:** Suchparameter eines gestarteten Arbeitsauftrags werden unveränderlich aufgezeichnet. Bei Änderungen legt der Nutzer einen neuen Auftrag an; eine bestehende Recherche wird nur mit ihren gespeicherten Parametern fortgesetzt.

### P-06: KI-Bewertung optional und manuell starten

Eine Bewertung erfolgt **nur nach bewusstem Nutzerstart**. Vorgesehen ist im MVP **ein einziges lokales KI-Modell über Ollama**; `qwen3:8b` ist ein vorläufiger Kandidat, noch keine technisch bestätigte Festlegung. Bewertungen können auf alle oder ausgewählte Organisationen bezogen werden. Die Anwendung unterscheidet zwischen vier **fachlichen Ergebniszuständen pro Organisation und Vereinsprofil**:

| Ergebniszustand | Voraussetzungen | Score |
|---|---|---|
| **Nicht bewertet** | Für diese Organisation und dieses Vereinsprofil wurde noch keine Bewertung durchgeführt. | Nein. |
| **Bewertet** | Ausreichende und nachvollziehbare Informationen für eine Einschätzung der Eignung als Kontaktkandidat. | Ja; Skala und Bewertungsmodell noch offen. |
| **Weitere Recherche erforderlich** | Entscheidende Angaben fehlen, sind unklar oder widersprechen sich. | Nein. |
| **Nicht geeignet** | Konkreter, belegter Ausschlussgrund im Kontext des gewählten Vereinsprofils. | Nein. |

- Stiftungen, Unternehmen und erfasste öffentliche Förderstellen erscheinen **in einer gemeinsamen Liste**.
- Der Zweck einer AG/GmbH belegt **keine** Sponsoringbereitschaft; eine Stiftung kann trotz passendem Registerzweck keine externen Gesuche annehmen.
- Unternehmen dürfen **ohne nachgewiesene frühere Sponsoringaktivität** bewertet werden, wenn genügend andere konkrete Indizien vorliegen. Der fehlende Sponsoringnachweis wird ausdrücklich kenntlich gemacht.
- Eine Einstufung ist mit Begründung und zugrunde liegenden Angaben nachvollziehbar darzustellen.
- Die Bewertung ist Entscheidungshilfe für eine **Kontaktaufnahme**, keine Prognose einer Förderzusage.

**Inzwischen festgelegt:** Der Bewertungsauftrag nutzt das hinterlegte Vereins-PDF und ein lokal betriebenes Ollama-Modell (Testkandidat `qwen3:8b`). Es werden keine festen Kriteriengewichte vorgegeben. **Weiter offen:** Mindestbelege, Kalibrierung einer möglichen 0–100-Skala und die tatsächliche Modellqualität auf der Zielhardware. Bei Ollama-Ausfall bleiben Import und Export verfügbar.

### P-07: Förderinformationen manuell ergänzen

- Die nutzende Person kann ergänzende Förderinformationen für eine Organisation erfassen.
- Als Quelle kommen u. a. Förderbedingungen, Projektlisten und Webseiten in Frage.
- Manuelle Angaben und ihre Quellen bleiben von den unveränderten Zefix-Originaldaten unterscheidbar.
- Nach der Ergänzung soll eine neue Eignungsprüfung auf Basis der **vorhandenen Daten** möglich sein.

**Bestätigt:** Ergänzungen erhalten einen Quellenbezug; Registerwerte und manuelle Ergänzungen werden getrennt gehalten. Welche Detailfelder die Eingabemaske benötigt, wird in den Prüfungen zu WP-07 konkretisiert.

### P-08: Gemeinsame Ergebnisliste und Excel-Export

- Die nutzende Person sieht eine gemeinsame Übersicht sämtlicher erfasster Kandidaten, einschliesslich des jeweiligen Bewertungszustands.
- **Bewertete** Organisationen werden nach dem künftigen Priorisierungsmodell geordnet; **unbewertete** und **ausgeschlossene** Fälle bleiben sichtbar, ohne fingierte Punktwerte.
- Ein Excel-Export wird **jederzeit auf ausdrücklichen Nutzerwunsch** aus den vorhandenen gespeicherten Daten erstellt, **auch ohne zuvor durchgeführte KI-Bewertung** und auch bei einer unterbrochenen Datenrecherche. Ein unvollständiger Datenbestand wird im Export gekennzeichnet.
- Der Export soll Registerangaben, Quellen, Bewertungsstatus und – **falls vorhanden** – Begründung und profilbezogene Eignung nachvollziehbar ausweisen. Unbewertete Einträge bleiben ohne Score und sind eindeutig als «Nicht bewertet» gekennzeichnet. Bei gemischt bewerteten Beständen dürfen fehlende Werte nicht als Nullpunkte interpretiert werden.
- Bei weiterverwendeten Zefix-Daten müssen deren **Herkunft** und **allfällige Veränderungen** gekennzeichnet werden.

**Festgelegt:** Die sechs Nutzspalten heissen «Organisation», «Rechtsform / Typ», «Ort», «Zweck / Tätigkeit», «Bewertung» und «Begründung». Suchparameter, Quelle und Teilbestandsstatus werden zusätzlich in einem Metadatenblatt dokumentiert. Offene Details bei Gleichstand und KI-Scorekalibrierung sind vor WP-06 zu prüfen.

## 6. Fachliche Statusübergänge eines Rechercheauftrags

Rechercheaufträge und einzelne Bewertungsresultate haben **unterschiedliche Statusmodelle**; sie dürfen nicht vermischt werden.

**Vorgeschlagenes Zustandsmodell eines Rechercheauftrags** (Namen und genaue Übergänge noch in den MVP-Anforderungen zu bestätigen):

```mermaid
stateDiagram-v2
    [*] --> Vorbereitet
    Vorbereitet --> Laufend: manuell starten
    Laufend --> Unterbrochen: Pause / unerwarteter Abbruch
    Unterbrochen --> Laufend: manuell fortsetzen
    Laufend --> Abgeschlossen: alle Kandidaten bearbeitet
    Laufend --> Fehlerzustand: nicht fortsetzbarer Fehler
    Fehlerzustand --> Unterbrochen: nach Prüfung / Behebung
```

Einzelne Fehler bei Kandidaten sollen möglichst nicht sämtliche bereits erzielten Ergebnisse verwerfen. Ob ein Auftrag bei einigen fehlgeschlagenen Kandidaten als «teilweise abgeschlossen» gelten darf, ist **noch offen**.

## 7. Fehler- und Sonderfälle

| Situation | Vorgeschlagenes fachliches Verhalten | Freigabestand |
|---|---|---|
| API zeitweise nicht erreichbar, Timeout oder Verbindung unterbrochen | Bereits gespeicherte Ergebnisse erhalten; Problem anzeigen; Fortsetzung nur manuell. | Grundsatz bestätigt; Wiederholungsstrategie offen. |
| Fehlende oder ungültige API-Zugangsdaten | Keine Abfrage fortsetzen; verständliche Fehlermeldung; keine Zugangsdaten in Exporten oder Protokollen. | Vorschlag; Sicherheitsdetail später. |
| Einzelne Organisation liefert keine Zweckbeschreibung | Als fehlend kennzeichnen; keine erfundene Zweckbeschreibung. | Aus fachlicher Datenregel abgeleitet. |
| Bereits erfasste UID erscheint erneut | Datensatz nicht doppelt anlegen; erneuten Abruf nur bei begründetem Aktualisierungsbedarf. | Grundsatz besprochen; genaue Regeln offen. |
| Unklare oder widersprüchliche Förderinformationen | Belege und Widerspruch sichtbar halten; falls nötig «Weitere Recherche erforderlich», ohne Score. | Grundsatz aus Domain Analysis. |
| Offensichtlich ungeeigneter Vorsorgefonds | Bei belegtem Ausschlussgrund «Nicht geeignet» ohne Score. | Grundsatz aus Domain Analysis. |
| Keine dokumentierte Sponsoringhistorie bei Unternehmen | Nicht automatisch ausschliessen; je nach anderen Belegen bewerten oder weitere Recherche verlangen. | Bestätigt. |
| Öffentliche Förderstelle nicht in Zefix | Nicht als nicht existent interpretieren; Verfahren zur Erfassung noch festzulegen. | Offen. |
| Browser oder Programm wird geschlossen | Bereits gesicherter Fortschritt bleibt erhalten; beim erneuten Öffnen **nicht** automatisch weiterlaufen. | Bestätigt. |
| Unvollständige regionale Kandidatenliste | Vollständigkeit nicht behaupten; Suchmethodik und Deckungsgrad, soweit ermittelbar, ausweisen. | Fachlicher Sicherheitsgrundsatz; Methode offen. |

## 8. Bestätigte Entscheidungen und neue Festlegungen

| ID | Entscheidung | Stand |
|---|---|---|
| DEC-001 | Unterschiedliche gemeinnützige Vereine konfigurierbar, Zauberlaterne als erster Anwendungsfall. | Bestätigt |
| DEC-002 | Mehrere Vereinsprofile dauerhaft speichern. | Bestätigt |
| DEC-003 | Eine nutzende Person, keine Mehrbenutzerverwaltung im MVP. | Bestätigt |
| DEC-004 (fortgeschrieben) | LINDAS für regionale Kandidatenermittlung, Zefix für Detaildaten; Förderinformationen manuell ergänzbar. | Bestätigt |
| DEC-005 | Eine gemeinsame priorisierte Liste für Stiftungen, Unternehmen und öffentliche Förderstellen. | Bestätigt |
| DEC-006 | Kein numerischer Score ohne ausreichende Informationsgrundlage. | Bestätigt |
| DEC-007 | Unternehmen sind ohne bekannte Sponsoringhistorie bei ausreichend anderen Anhaltspunkten bewertbar. | Bestätigt |
| **DEC-008** | **Zefix-Recherchen werden im MVP ausschliesslich manuell gestartet; Fortschritt wird dauerhaft gespeichert.** | **Bestätigt** |
| **DEC-009** | **Unterbrochene Recherchen werden ausschliesslich durch eine ausdrückliche Nutzeraktion fortgesetzt.** | **Bestätigt** |
| **DEC-010** | **LINDAS zur regionalen Ersterfassung, Zefix REST API zur Ergänzung der Registerdetails; technische Verifikation offen.** | **Bestätigt** |
| **DEC-011** | **KI-Bewertung ist optional und wird separat manuell gestartet; ein lokales Modell über Ollama ist für den MVP vorgesehen, konkrete Modellwahl offen.** | **Bestätigt** |
| **DEC-012** | **Excel-Export jederzeit aus gespeicherten Daten, ohne vorausgehende KI-Bewertung, auch bei teilweiser Erfassung; fehlende Bewertungen erkennbar.** | **Bestätigt** |

## 9. Offene Fragen für Phase 4 – MVP Requirements

Die folgenden **Nachweise** sind ungeachtet der bestätigten Prozesse noch vor den jeweiligen Implementierungspaketen zu führen:

1. Tatsächliche LINDAS-Abfrage nach amtlicher Gemeinde und Rechtsform, Verknüpfung zu Zefix, Aktivstatus und Dublettenverhalten (WP-01).
2. Fachlich nachvollziehbare Evidenzschwelle und Scorekalibrierung für unterschiedliche Organisationsarten; die 0–100-Skala ist noch **nicht validiert** (vor WP-06).
3. Technische Qualität und Geschwindigkeit des Ollama-Modells auf der tatsächlichen RTX 3070 (WP-06).
4. Sichere Wiederaufnahme nach Absturz, Speicherung und Erhalt von Teilbeständen (WP-02).
5. Datennutzungsbedingungen, Metadaten und Excel-Formelsicherheit (WP-01/WP-05).

Alle bereits bestätigten UX-, Export-, Quellen- und PDF-Entscheidungen stehen in [`04_MVP_Requirements.md`](04_MVP_Requirements.md).

## 10. Geltungsstand und Quellen

**Bestätigt:** DEC-001 bis DEC-012 einschliesslich der in Phase 4 nachgetragenen Änderungen. **Noch offen:** fachliche Detailregeln, technische Quellprüfung und Status- und Fehlerdetails. Aus offenen Fragen werden erst nach ausdrücklicher Entscheidung verbindliche MVP-Anforderungen.

**Quellenbasis:**

- [`01_Problem_Statement.md`](01_Problem_Statement.md) (fachliche Ausgangslage; Freigabe laut Gespräch).
- [`02_Domain_Context.md`](02_Domain_Context.md) (freigegebene Domain Analysis, konsolidierter Stand).
- AI Software Project Playbook v1.3 (Prozess- und Freigabevorgaben).
- E-Mail des Bundesamts für Justiz im Projektgespräch (Zugang, Nutzungsbedingungen und schonende API-Nutzung).
- Bestätigungen im Projektgespräch vom 28. November 2026, insbesondere zum manuellen Start und zur manuellen Wiederaufnahme.

**Kein Prototyp und keine Implementierung** sind im Rahmen dieses Konzeptionsdokuments erstellt worden.

**Konsolidierung:** Optionaler PDF-/KI-Zweig und unabhängiger Export, manuelle öffentliche Förderstellen, alle amtlichen Rechtsformen im Filter und dateibasierte Speicherung sind eingearbeitet. Technische Machbarkeit bleibt als WP-01/WP-06-Prüfung offen.
