# 05 – Datenmodell und dateibasierte Speicherung

> **Aktualisierung v0.9.22-rc.2:** Dieses historische Konzept bleibt als Entwicklungsgrundlage erhalten. Für die Bewertung, Kategorien, Datenhaltung und Exportdetails gelten die später freigegebenen Regeln in AGENTS.md, README.md und [Dokument 41](41_AI_Assessment_Optimisation_v0.9.22-rc.2.md). Frühere Score- und Vierkategorien-Entwürfe sind nicht mehr massgebend; SQLite ist der aktive Speicher.

**Projekt:** Fundraising Finder  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Status:** Phase 5 freigegeben; dateibasiertes Modell für den konsolidierten Konzeptstand  
**Grundlagen:** [`04_MVP_Requirements.md`](04_MVP_Requirements.md), [`03_Process_Design.md`](03_Process_Design.md), [`02_Domain_Context.md`](02_Domain_Context.md) sowie die bestätigte Vereinfachung «Excel statt SQLite».

> **Änderung gegenüber v0.1:** Der MVP benötigt **keine relationale Datenbank**. Eine Excel-Arbeitsmappe bildet den nutzbaren Datenbestand und den Export ab. Für zuverlässiges Unterbrechen und Fortsetzen sind kleine lokale Arbeits-/Fortschrittsdateien erlaubt. Das fachliche Datenmodell (Organisation, Recherche, Verein, Bewertung) bleibt bestehen, wird aber nicht zwingend in Datenbanktabellen umgesetzt. **Keine Software wird in dieser Phase implementiert.**

## 1. Ziel und bestätigte Entscheidungen

Der Nutzer wählt Gemeinden und amtliche Rechtsformen aus, startet einen einmaligen oder später erneut ausgelösten Registerabruf, erhält eine Excel-Liste und kann diese optional anhand eines gespeicherten Vereins-PDFs mit einer lokalen Ollama-KI bewerten. Für diesen Arbeitsablauf ist ein **dateibasierter MVP** ausreichend.

**Bestätigt:**

1. **Excel als zentrales sichtbares Ergebnis und wiederöffnbarer Arbeitsstand**, statt einer fest vorausgesetzten SQLite-Datenbank.
2. Ein Import kann ausdrücklich gestartet, unterbrochen und später **nur nach Klick** fortgesetzt werden. Erfolgreich erfasste Daten bleiben erhalten.
3. Die Auswahl erfolgt über amtliche Gemeinden mit stabilen Kennungen sowie über den offiziellen Rechtsformkatalog; zunächst sind alle Rechtsformen aktiviert.
4. Registerdaten sind profilunabhängig. Bewertungen und Notizen beziehen sich auf **ein konkretes Vereinsprofil**; mehrere Vereine dürfen unterschiedliche Einschätzungen desselben Datensatzes besitzen.
5. Manuelle Ergänzungen werden nicht bei Quellenaktualisierungen überschrieben; vorhandene Ergebnisse werden bei relevanten Änderungen als «veraltet» gekennzeichnet.
6. Der **Excel-Export ist jederzeit möglich**, auch ohne PDF und ohne KI; die Nutzeransicht hat sechs vereinbarte Spalten.
7. Öffentliche Förderstellen ausserhalb der erfassten Registerquellen können manuell ergänzt werden.

**Später technisch zu prüfen:** tatsächliche Absturzfestigkeit und Wiederherstellung der vorgesehenen JSONL-/JSON-Arbeitsdateien, Synchronisierung unabhängiger Excel-Dateien (nicht im MVP), externe Änderungen direkt in Excel (nicht automatisch importiert), konkrete LINDAS-Zuordnung und Modellqualität von Ollama. Ein Arbeitsordner pro Recherche und Excel als regenerierbares Nutzerartefakt sind in Phase 6 bestätigt.

## 2. Einfache Speicherstrategie für den MVP

### 2.1 Sichtbarer Arbeitsbestand

Für eine Recherche oder einen wieder aufgenommenen Arbeitsstand gibt es eine **Excel-Arbeitsmappe**. Diese enthält:

- **`Ergebnisse`**: die sechs für den Nutzer vorgesehenen Spalten, auch bei fehlenden Bewertungen.
- **`Metadaten`**: Suchgemeinden (Name, Kanton, BFS-ID), ausgewählte Rechtsformcodes, Abfragezeitpunkt, Datenstand, Vollständigkeit und Quellenhinweise.
- **`Registerdaten` (intern)**: UID/Quellkennungen, offizielle Rechtsformcodes, Sitzgemeinde-ID, Originalzweck, Aktualität und allenfalls weitere technisch nötige Attribute. Diese Angaben müssen nicht in den sechs Nutzspalten erscheinen.
- **`Bewertungen` (intern, falls vorhanden)**: Vereinsprofilkennung, Grundlage/PDF-Version, Organisation, Status, allfälliger Score, Begründung, Modell und Bewertungszeitpunkt.

«Intern» bedeutet ein für die Anwendung vorgesehenes Tabellenblatt (optional ausgeblendet), **kein Schutz gegen Einsicht oder Bearbeitung**. Diese Blätter sind für Nachvollziehbarkeit und die spätere Wiederverwendung gedacht, nicht als Sicherheitsmechanismus.

### 2.2 Unterbruch und Wiederaufnahme

Eine `.xlsx`-Datei sollte bei langer Bearbeitung **nicht nach jedem einzelnen API-Ergebnis neu gespeichert** werden. Während des Laufs darf die Anwendung eine kleine lokale, fortlaufend geschriebene Arbeitsdatei (z. B. JSONL) und eine Statusdatei (z. B. JSON) verwenden. Diese enthalten die bereits erfassten Einträge, Suchparameter, den Bearbeitungsstand und allfällige Fehler. Nach einem Unterbruch werden sie eingelesen; weitere API-Abfragen erfolgen erst durch «Fortsetzen».

Die Anwendung muss sicherstellen, dass **Daten und Fortschrittsmarker nicht auseinanderlaufen**: Ein Eintrag darf erst als «erfolgreich» gelten, wenn seine Daten sicher gespeichert sind. Die endgültige Excel-Datei wird aus dem konsistenten Arbeitsstand erzeugt bzw. aktualisiert; Phase 6 sieht temporäre Dateien und einen sicheren Austausch vor. Die tatsächliche Absturzfestigkeit ist in WP-02/WP-05 zu testen.

**Wichtig:** Die kleinen Arbeitsdateien sind **kein zusätzliches, vom Nutzer zu verwaltendes Datenbanksystem**. Sie dienen nur der sicheren Verarbeitung und müssen für normale Anwender nicht sichtbar sein.

### 2.3 Wiederöffnung und mehrere Vereine

- Die Anwendung kann einen vorhandenen Arbeitsstand/Excel-Datensatz später **erneut öffnen** und die unbewerteten Einträge bewerten.
- Die gleichen Registereinträge können für unterschiedliche Vereinsprofile bewertet werden. Bewertungen werden anhand von **Organisationskennung + Vereinsprofilkennung + Profilversion** zugeordnet und nicht überschrieben, wenn der Verein gewechselt wird.
- Der Verein hinterlegt sein textlesbares PDF einmalig; die Datei und die extrahierte Textbasis werden lokal geführt.
- **Vereinsübergreifende Wiederverwendung innerhalb desselben Arbeitsbestands** ist möglich. Eine globale automatische Zusammenführung beliebiger separater Excel-Dateien ist **nicht** Teil des bestätigten MVP. Das ist die bewusste Vereinfachung gegenüber einem zentralen Datenbankbestand.

## 3. Fachliche Datenobjekte (ohne Datenbankpflicht)

| Objekt | Mindestangaben | Rolle im dateibasierten MVP |
|---|---|---|
| **Gemeinde** | BFS-ID, Name, Kanton, Katalogstand | Gültige Mehrfachauswahl, intern eindeutig. |
| **Rechtsform** | Offizieller Code, Bezeichnung, Katalogstand | Checkbox-Auswahl und unveränderte Quellenklassifikation. |
| **Organisation** | Beständige Quellkennung/UID sofern verfügbar, Name, Rechtsform, Sitz, Zweck, Datenherkunft, Abrufzeitpunkt | Einmal je identifizierter Quelle im jeweiligen Arbeitsbestand. |
| **Manuelle Zusatzinformation** | Organisation, Inhalt, Quelle, Erfassungszeitpunkt | Allgemeine Informationen von amtlichen Feldern getrennt. |
| **Recherche / Arbeitsauftrag** | Ausgewählte Gemeinden/Rechtsformen, Auftragskennung, Zustand, Fortschritt, Fehler | Grundlage für Pause, Fortsetzung und Teil-Export. |
| **Vereinsprofil** | Profilkennung, Vereinsname, PDF-Datei, Textbasis/Version | Bestimmt den Kontext der optionalen KI-Bewertung. |
| **Vereinsspezifische Angaben** | Profilkennung, Organisationskennung, Notiz/Kontaktstatus sofern benutzt | Dürfen nicht in fremde Vereinsprofile geraten. |
| **KI-Bewertung** | Profilkennung, Organisationskennung, PDF-Version, Status, optionaler Score, Begründung, Quellenbezug, Modell, Zeitpunkt, «veraltet» | Pro Verein fachlich getrennt. |

Die Begrifflichkeiten sind **logische Entitäten**, keine Forderung nach acht Datenbanktabellen oder acht Dateien.

## 4. Identität, Dubletten und Herkunft

- Die Register-UID bzw. eine andere geeignete **stabile Quellkennung** dient nach technischer Prüfung zur Wiedererkennung. Bei Zweigniederlassungen wird nicht allein aufgrund des Namens ein Datensatz mit dem Hauptsitz verschmolzen.
- Derselbe identifizierte Eintrag soll **innerhalb eines Arbeitsstands** nicht mehrfach erscheinen, auch wenn er durch mehrere Suchgebiete oder Suchläufe gefunden wird.
- Daten aus LINDAS/Zefix bleiben von KI-Einschätzungen und manuell erfassten Aussagen unterscheidbar; Herkunft und Abrufdatum werden in der Mappe gespeichert.
- Der exakte amtliche **Rechtsformcode** bleibt erhalten. «AG» oder «Stiftung» in der sichtbaren Spalte ist nur die lesbare Darstellung des offiziellen Werts.
- Die Sitzgemeinde wird anhand der **amtlichen Kennung** ausgewählt und geprüft; Ortsteile oder freie Texte werden nicht ungeprüft in eine API-Anfrage übernommen.
- Unbekannte und nicht vorhandene Felder bleiben **unbekannt/leere Werte**, statt durch Annahmen ersetzt zu werden.
- Ein Import erfasst nur den tatsächlich verfügbaren Registerbestand der gewählten Datenquelle, **keine Vollständigkeit aller Organisationen** der Region.

## 5. Bewertungszustände und Gültigkeit

| Status in der Excel-Anzeige | Numerischer Score | Bedeutung |
|---|---|---|
| **Nicht bewertet** | Leer | Noch kein KI-Lauf für diese Organisation und dieses Vereinsprofil. |
| **Bewertet** | Numerisch; **0–100 vorläufig vorgeschlagen** | Ausreichende konkrete Informationen; Begründung vorhanden. Die endgültige Skala/Kalibrierung ist fachlich noch nicht geprüft. |
| **Weitere Recherche erforderlich** | Leer | Datengrundlage reicht für belastbare Bewertung nicht aus. |
| **Nicht geeignet** | Leer | Belegter Ausschlussgrund, mit Begründung. |

**«Veraltet» ist eine zusätzliche Kennzeichnung** eines bestehenden Ergebnisses, nicht eine automatisch neue fachliche Bewertung. Werden relevantes Vereins-PDF, Registerzweck oder belegte Förderinformation geändert, kann eine erneute Bewertung erforderlich sein. Fehlende Sponsoringhistorie allein schliesst eine Bewertung eines Unternehmens nicht aus. Die endgültige Score-Kalibrierung bleibt Gegenstand eines Qualitätstests und ist **noch nicht empirisch bestätigt**.

## 6. Excel-Ausgabe (unverändert: sechs sichtbare Spalten)

| Spalte | Inhalt |
|---|---|
| **Organisation** | Offizieller oder manuell erfasster Name. |
| **Rechtsform / Typ** | Amtliche Rechtsform bzw. Kennzeichnung einer manuell erfassten Förderstelle. |
| **Ort** | Gemeinde (und bei Bedarf Kanton). |
| **Zweck / Tätigkeit** | Registerzweck bzw. manuell belegte Beschreibung. |
| **Bewertung** | Score oder Status, niemals 0 als Platzhalter für «nicht bewertet». |
| **Begründung** | KI-Einschätzung, Ausschlussgrund oder festgestellte Informationslücke. |

Sortierung bei vorhandenen Scores: absteigend bewertete Organisationen zuerst; Einträge ohne Score bleiben im Export enthalten. Bei noch laufender oder unterbrochener Recherche muss der Export als **Teilbestand** erkennbar sein.

**Sicherheits-/Qualitätsanforderung:** Importierte Register- und Freitexte sind Daten, keine Excel-Formeln. Die Exporterzeugung muss Formeleinschleusung über Zeichenfolgen mit führendem `=`, `+`, `-` oder `@` verhindern und technische Datenwerte nicht stillschweigend umwandeln. Das konkrete Vorgehen wird in Phase 6 spezifiziert.

## 7. Aktualisierung – bewusst einfach gehalten

1. Ein vorhandener Arbeitsstand kann wieder geöffnet werden; gespeicherte Einträge werden nicht unnötig neu erfasst.
2. Bei **bewusst neu gestarteter Aktualisierung** werden identifizierte neue Datensätze hinzugefügt und bekannte Registerfelder anhand ihrer Quelle aktualisiert.
3. Manuell ergänzte Informationen und vereinsbezogene Bewertungen bleiben bestehen.
4. Betroffene Bewertungen werden bei geänderter Bewertungsgrundlage **als veraltet markiert** und nicht kommentarlos überschrieben.
5. Ein Datensatz wird nicht automatisch gelöscht, bloss weil er in einem späteren Abruf fehlt.
6. Für mehrere **unabhängig erstellte** Excel-Arbeitsmappen ist keine automatische Synchronisation garantiert. Ein gemeinsamer Arbeitsstand sollte innerhalb der Anwendung weiterverwendet werden.

## 8. Akzeptanzkriterien für den dateibasierten MVP

1. Eine Recherche mit mehreren Gemeinden und Rechtsformen liefert eine Excel-Datei mit den **sechs sichtbaren Spalten** und nachvollziehbaren Suchparametern im Metadatenblatt.
2. Eine unterbrochene Recherche bewahrt bereits erfolgreich gespeicherte Ergebnisse; nach Neustart geschehen **keine** weiteren Zefix- oder LINDAS-Abfragen ohne Klick.
3. Ein wiederholter Eintrag mit derselben geeigneten Registeridentität wird innerhalb des geöffneten Arbeitsbestands nicht dupliziert.
4. Eine vorhandene Excel-Arbeitsmappe beziehungsweise ihr zugehöriger Arbeitsstand kann erneut geöffnet und **nachträglich** für ein Vereinsprofil bewertet werden.
5. Für dieselbe Organisation bleiben Bewertungen unterschiedlicher Vereinsprofile getrennt und referenzieren die zugehörige PDF-Version.
6. Export ohne PDF und ohne Ollama zeigt alle vorhandenen Einträge als «Nicht bewertet» und lässt den Score leer.
7. Ein Export während eines unvollständigen Imports ist ausdrücklich als Teilbestand gekennzeichnet.
8. Eine Registeraktualisierung überschreibt keine manuelle Information; geänderte Grundlagen markieren die betroffenen Bewertungen als veraltet.
9. Die Anwendung verhindert, dass untrusted Freitextinhalte beim Excel-Export als Formeln ausgeführt werden.

## 9. Bewusste Grenzen und offene Punkte für Phase 6

- **Keine zentrale SQLite-Datenbank**, keine Installation oder Verwaltung eines Datenbankservers.
- Ein Arbeitsstand wird im MVP als **eine zusammengehörige lokale Dateigruppe** behandelt. Freies Bearbeiten/Umbenennen einzelner interner Blätter oder Arbeitsdateien ausserhalb der Anwendung kann die Wiederaufnahme beeinträchtigen. Die UI soll dies möglichst verhindern bzw. verständlich melden.
- **Keine automatische Synchronisation** mehrerer unabhängig exportierter/extern bearbeiteter Excel-Dateien. Ob und wie externe Excel-Änderungen später wieder importiert werden, ist eine separate Erweiterung bzw. technische Prüfung.
- **Phase 6 hat für den MVP festgelegt:** Robuste, lokale JSONL-/JSON-Arbeitsdateien sind der führende verarbeitete Datenstand; Excel ist das aus ihnen jederzeit regenerierbare Nutzerartefakt. Die konkrete Schreibsicherheit muss noch getestet werden. Keine relationale Datenbank wird vorausgesetzt.
- Vor Implementierung verifizieren: LINDAS-Gemeindeabfrage anhand offizieller IDs, Rechtsformabbildung, Zefix-Detailabruf, API-Nutzungsregeln, UID-Sonderfälle, lokale PDF-Textextraktion sowie Modellleistung/Scorequalität.
- Bei grossen oder mehreren simultanen Projekten ist der dateibasierte Ansatz begrenzter als eine zentrale Datenbank. Ein späterer Wechsel zu SQLite bleibt möglich, ist **aber nicht MVP-Umfang**.

---

**Stand:** Phase 5 ist fachlich freigegeben. Phase 6 hat die lokale Ordnerstruktur, JSONL-/JSON-Persistenz und Excel-Export präzisiert. Noch nicht durchgeführt sind die Realtests zur Datei- und Schnittstellenintegrität.
