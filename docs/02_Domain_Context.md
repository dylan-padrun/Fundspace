# 02 – Domain Context

**Projekt:** Fundraising Finder  
**Dokumentstatus:** Phase 2 freigegeben; für das Gesamtpaket konsolidiert (technische Nachweise offen)  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Phase:** 2 – Domain Analysis  
**Grundlagen:** [`01_Problem_Statement.md`](01_Problem_Statement.md); führend für den aktuellen MVP: [`04_MVP_Requirements.md`](04_MVP_Requirements.md)

## 1. Zweck dieses Dokuments

Dieses Dokument beschreibt die fachlichen Begriffe, Informationsquellen und grundlegenden Regeln für die Identifikation und Vorauswahl potenzieller Geldgeber. Es spezifiziert **noch keine** Softwarearchitektur, verbindliche Bewertungsformel oder vollständigen MVP-Anforderungskatalog. Diese Themen werden in späteren Phasen entschieden.

**Arbeitsgrundsatz:** Registerdaten, manuell recherchierte Förderinformationen und softwareseitige Einschätzungen sind nachvollziehbar zu trennen.

## 2. Ausgangslage und Geltungsbereich

- Der Fundraising Finder ist als **Einzelbenutzer-Anwendung** mit **mehreren dauerhaft gespeicherten Vereinsprofilen** vorgesehen.
- Er soll für gemeinnützige Vereine nutzbar sein. **Die Zauberlaterne Rapperswil-Jona** ist der erste Anwendungsfall, nicht eine fest einprogrammierte Förderlogik.
- Der Zweck der Anwendung ist die **Recherche und Priorisierung möglicher Geldgeber**; sie darf keine tatsächliche Förderzusage suggerieren.
- Es existiert **noch kein Prototyp**. Die derzeitige Arbeit ist ausschliesslich konzeptionell.

## 3. Begriffe

| Begriff | Fachliche Bedeutung |
|---|---|
| **Vereinsprofil** | Gespeicherte Beschreibung eines gemeinnützigen Vereins und seiner Zwecke, Zielgruppen, Aktivitäten, Förderbedürfnisse und Suchregionen. |
| **Einzugsgebiet** | Vom Nutzer ausgewählte aktuelle politische Gemeinden, in denen nach Registerorganisationen recherchiert wird. Der Sitz einer Organisation ist nicht zwingend ihr Fördergebiet. |
| **Organisation** | Beliebige verfügbare Handelsregistereinheit unabhängig von ihrer Rechtsform oder ergänzend manuell erfasster Kandidat, beispielsweise eine öffentliche Förderstelle. |
| **Handelsregisterzweck** | Offiziell eingetragene Zweckbeschreibung einer Handelsregisterorganisation. Sie ist **nicht identisch mit einer Förderrichtlinie**. |
| **Förderinformation** | Zusätzliche Information über mögliche Unterstützung, z. B. Förderbereiche, zulässige Begünstigte, geografische Beschränkungen, Gesuchsverfahren, dokumentierte Förderpraxis. |
| **Evidenz/Beleg** | Quelle und konkrete Aussage, auf die sich eine Einschätzung stützt; mit Herkunft und Datum. |
| **Eignungsbewertung** | Begründete Einschätzung, ob eine **Kontaktaufnahme** für ein bestimmtes Vereinsprofil sinnvoll ist – keine Vorhersage einer Förderzusage. |
| **Ranking** | Einheitliche Arbeitsliste mit nach Priorität geordneten bewerteten Organisationen. |

## 4. Kategorien potenzieller Geldgeber

**Keine Importausschlüsse nach Kategorie:** Die nachstehenden Abschnitte erklären die fachlichen Besonderheiten bestimmter Kandidaten. Der tatsächliche Import umfasst standardmässig **alle amtlichen Rechtsformen**; der Nutzer kann sie vor dem Start über Checkboxen eingrenzen. Die Rechtsform selbst wird aus dem amtlichen Katalog übernommen, nicht von der KI erfunden.

### 4.1 Förderstiftungen und andere Stiftungen

- Der Registerzweck kann Hinweise auf die Förderausrichtung geben, belegt aber nicht, dass eine Stiftung externe Gesuche entgegennimmt.
- Die Rechtsform «Stiftung» ist allein **kein** positives Eignungskriterium. Beispielsweise sind Pensionskassen und patronale Wohlfahrtsfonds häufig zweckgebunden und keine allgemeinen externen Förderstiftungen.
- Ausschluss, weitere Recherche oder Bewertung erfolgen anhand **konkreter, dokumentierter Angaben**.

### 4.2 Unternehmen

- Der im Handelsregister eingetragene Unternehmenszweck beschreibt in erster Linie die Geschäftstätigkeit. Er belegt weder Sponsoringwillen noch -budget.
- **Bestätigte Entscheidung:** Ein Unternehmen **darf auch ohne dokumentierte frühere Sponsoringaktivität bewertet werden**, wenn für das jeweilige Vereinsprofil ausreichend andere konkrete, relevante Anhaltspunkte vorliegen.
- Fehlen Nachweise bisheriger Förderung, ist das ausdrücklich festzuhalten. Solche fehlenden Nachweise sind **nicht** automatisch als Gegenbeweis zu behandeln.
- **Noch offen:** Die fachlich überprüfbaren Mindestvoraussetzungen und die Gewichtung der Kriterien sind noch festzulegen. Ein regionaler Sitz allein soll nicht unbesehen für eine hohe Bewertung genügen.

### 4.3 Öffentliche Hand

- Die Nutzerperspektive umfasst auch **Gemeinden, Kantone und öffentliche Förderstellen** in derselben Ergebnisliste.
- Handelsregisterdaten sind keine vollständige Quelle öffentlicher Fördermöglichkeiten und Förderrichtlinien. Deren Zuständigkeit, Förderbereich und Gesuchsbedingungen benötigen weitere Informationen.
- **Bestätigt:** Öffentliche Förderstellen, die nicht aus Registerquellen hervorgehen, werden im MVP **manuell** mit Quellenbezug erfasst. Eine automatische Ermittlung konkreter Förderprogramme ist nicht Teil des MVP.

## 5. Informationsquellen und Datenherkunft

### 5.1 LINDAS zur regionalen Erfassung und Zefix PublicREST für Details

**Aktuell bestätigt:** LINDAS dient als vorgesehene Quelle zur regionalen Ersterfassung; die Zefix REST API ergänzt Registerdetails. Die tatsächliche Verknüpfung und Vollständigkeit über Gemeinde-/Rechtsformkennungen werden in WP-01 geprüft. Die offizielle Zefix-OpenAPI-Spezifikation bietet insbesondere:

| Schnittstellenfunktion | Offiziell dokumentiert | Fachliche Bedeutung |
|---|---|---|
| `POST /api/v1/company/search` | Namenssuche, optional eingegrenzt nach Sitzgemeinde, Kanton, Rechtsform und Status | Identifikation von Handelsregisterorganisationen |
| `GET /api/v1/company/uid/{id}` | Detaildatensatz für eine UID | Ergänzung um Registerzweck und weitere Detailinformationen |
| `GET /api/v1/community` | Gemeinden mit BFS-Nummer | Geografische Zuordnung |
| `GET /api/v1/legalForm` | Rechtsformen und Codes | Klassifikation |

Zum Detaildatensatz gehören laut Spezifikation u. a. `name`, `uid`, `legalForm`, `legalSeat`, `canton`, `status`, `purpose`, `address` sowie Links zur Detailansicht beziehungsweise zum kantonalen Auszug.

**Wichtige technische Recherchegrenze:** Im dokumentierten Zefix-Suchschema `CompanySearchQuery` ist `name` als Pflichtfeld angegeben. Ein reiner Gemeinde- oder Kantonsfilter ist damit **keine gesicherte Vollerhebung**. Die vorgesehene regionale LINDAS-Abfrage und deren Zuordnung zu Zefix müssen **vor dem eigentlichen Registerimport in WP-01** praktisch verifiziert werden. «Alle Einträge» bedeutet nur die von den tatsächlich verwendeten Quellen verfügbaren Datensätze innerhalb der gewählten Kriterien.

**Quellen:**
- Offizielles Open-Data-Angebot des Bundesamts: <https://opendata.swiss/de/dataset/zefix-zentraler-firmenindex> (konkrete Abfrage noch nicht technisch bestätigt)
- Offizielle OpenAPI-Spezifikation: <https://www.zefix.admin.ch/ZefixPublicREST/v3/api-docs> (geprüft 28.11.2026)
- Swagger-Oberfläche: <https://www.zefix.admin.ch/ZefixPublicREST/swagger-ui/index.html>

### 5.2 Manuelle Förderinformationen

Als ergänzende Informationen können im MVP manuell hinterlegt werden:

- Förderbereiche und Zielgruppen;
- geografische Förderbeschränkungen;
- Hinweise zur Förderung externer Organisationen;
- öffentlich dokumentierte Förderaktivitäten;
- Gesuchsverfahren, Einreichbedingungen und Fristen;
- öffentliche Kontaktangaben.

Zu jeder Ergänzung sollten **Quelle, Erfassungs- beziehungsweise Prüfdatum und Art der Information** erkennbar sein. Ob alle genannten Felder Pflichtfelder werden, entscheidet erst die Anforderungsspezifikation.

### 5.3 Quelle und Einschätzung getrennt halten

Mindestens drei Informationsarten sind fachlich zu unterscheiden:

1. **Originale Registerinformation** – Zefix, unverändert übernommen.
2. **Manuell ergänzter Beleg** – vom Nutzer dokumentierte Fremdinformation samt Quelle.
3. **Systemseitige Einschätzung** – daraus abgeleiteter Status, Score und Begründung.

Unbekannt, nicht geprüft und nachweislich nicht erfüllt sind unterschiedliche Sachverhalte. Eine fehlende Angabe darf nicht in eine negative Tatsache umgedeutet werden.

## 6. Grundregeln für die Eignungsbeurteilung

### 6.1 Einheitliche Ergebnisliste

**Bestätigt:** Alle tatsächlich importierten Registereinträge unabhängig von ihrer Rechtsform sowie manuell ergänzte Kandidaten erscheinen **in einer gemeinsamen Liste**. Bei vorhandenen geprüften Scores kann diese priorisiert werden; ohne KI-Bewertung bleibt sie eine unbewertete Registerliste. Eine numerische Vergleichbarkeit unterschiedlicher Rechtsformen muss fachlich validiert werden.

### 6.2 Status statt Scheinpräzision

**Bestätigt:** **Nur Organisationen mit ausreichender Informationsgrundlage** erhalten einen numerischen Eignungswert. Für das aktuelle MVP sind **vier** fachliche Ergebniszustände bestätigt:

| Zustand | Aussage | Numerischer Score |
|---|---|---|
| **Nicht bewertet** | Die optionale KI-Bewertung wurde für diesen Verein noch nicht gestartet. | Nein |
| **Bewertet** | Ausreichende, konkrete Belege für eine begründete Eignungseinschätzung | Ja, nach noch zu definierendem Modell |
| **Weitere Recherche erforderlich** | Entscheidende Angaben fehlen oder sind nicht verlässlich | Nein |
| **Nicht geeignet** | Konkreter, belegter Ausschlussgrund für das ausgewählte Vereinsprofil | Nein |

Diese Statusbezeichnungen sind in der Anforderungsspezifikation bestätigt. Die numerische Skala 0–100 bleibt bis zu einem Qualitätstest ein **Vorschlag**, keine kalibrierte Erfolgswahrscheinlichkeit.

### 6.3 Fallunterscheidungen

- **Stiftung:** Eine zweckgebundene Vorsorgestiftung kann bei eindeutiger Beschränkung auf Mitarbeitende als ungeeignet gelten. Eine breite Zweckbestimmung ohne bestätigte Förderung externer Organisationen ist sorgfältig zu prüfen.
- **Unternehmen:** Auch ohne bekannte Sponsoringhistorie kann eine Eignungsbewertung sinnvoll sein; sie benötigt ausreichend belastbare Hinweise auf eine passende Kontaktaufnahme. Der fehlende Sponsoringnachweis wird sichtbar gemacht.
- **Öffentliche Förderstelle:** Ohne Klarheit zu Zuständigkeit und Fördergegenstand soll keine positive Bewertung vorgetäuscht werden.
- **Konfliktfall:** Widersprechen sich Quellen, ist dies zu kennzeichnen und gegebenenfalls weitere Recherche erforderlich.

**Bestätigt:** Die optionale Bewertung soll ein lokal betriebenes Ollama-Modell mit dem textlesbaren PDF des ausgewählten Vereins als Kontext verwenden. **Offen:** exakte Skala und Kalibrierung, Mindestbelege, Vergleichbarkeit über Rechtsformen, fachlich tragfähige Grenzwerte und Qualität des konkreten Modells. Es gibt keine bestätigten starren Kriteriengewichte.

## 7. Datenwiederverwendung, Aktualität und Nutzungsbedingungen

- Registerdaten sollen möglichst **einmal erhoben und für mehrere Vereinsprofile wiederverwendet** werden. Ein neues Vereinsranking soll keine unnötige neue Zefix-Abfrage auslösen.
- Laut der im Chat bereitgestellten Antwort des Bundesamts für Justiz ist die API-Nutzung kostenlos. Der Anbieter nennt keine starre Obergrenze, empfiehlt jedoch, auf **regelmässige Massenabfragen** zu verzichten, und kann Zugänge bei Beeinträchtigung des Betriebs sperren.
- Bei Weiterverwendung der Zefix-Daten ist die **Datenherkunft zu nennen** und auf Änderungen an Originaldaten hinzuweisen. Die API-Angaben sind **ohne Gewähr** und nicht rechtsverbindlich.
- Für die erste Erfassung wurde ein Gesamtbedarf von höchstens ungefähr **1'000 Abfragen** geschätzt. Dies ist **keine behördlich bestätigte Quote**.
- **Inzwischen bestätigt:** Recherchen werden nur manuell gestartet und nach Unterbruch nur explizit manuell fortgesetzt. Ein lokaler dateibasierter Arbeitsstand und schonende Wiederverwendung sind vorgesehen. **Weiterhin technisch offen:** konkrete Abfragerate, Wiederholungsstrategie, Datenstandprüfung und Aktualisierung bei geänderten Quellwerten.

## 8. Anforderungen des ersten Anwendungsfalls (Zauberlaterne)

Aus den bereitgestellten Vereinsunterlagen ergeben sich als beispielhafte fachliche Themen:

- kulturelle Bildung und Filmbildung für Kinder von 6 bis 12 Jahren;
- kulturelle Teilhabe, Zugänglichkeit und Inklusion;
- regionale Verankerung in Rapperswil-Jona und umliegenden Gemeinden;
- Unterstützung durch Stiftungen, Unternehmen und öffentliche Hand;
- individuelle Prüfung, ob der Zweck oder das Engagement der jeweiligen Organisation zu diesem Vereinsprofil passt.

Für den Verein sind die Vorgaben des Schweizerischen Dachvereins bei der Mittelbeschaffung zu beachten; insbesondere wird die Koordination von Stiftungsanfragen mit der zuständigen Kontaktperson empfohlen. Diese **vereinsbezogene** Vorgabe darf nicht als allgemeine, feste Regel für alle Vereinsprofile übernommen werden.

**Quellen:** Präsentationsdossier Rapperswil 2025–2026; Pflichtenheft Fundraising; Fundraising-Leitfaden vom 31.10.2026; Strategie DVZL 2025–2027; Sponsoring-Dossier.

## 9. Bestätigte Entscheidungen und offene Punkte

### 9.1 Bestätigte Entscheidungen (aus dem Gespräch)

| ID | Entscheidung |
|---|---|
| DEC-001 | Für unterschiedliche gemeinnützige Vereine konfigurierbar; Zauberlaterne als erster Anwendungsfall. |
| DEC-002 | Mehrere Vereinsprofile dauerhaft speichern und auswählen. |
| DEC-003 | MVP für eine Einzelperson; keine Benutzerverwaltung. |
| DEC-004 (fortgeschrieben) | LINDAS für regionale Kandidatenermittlung, Zefix für Detaildaten; Förderinformationen im MVP manuell ergänzbar. |
| DEC-005 (erweitert) | Eine gemeinsame Ergebnisliste für alle verfügbaren amtlichen Rechtsformen sowie manuell ergänzte Förderstellen; priorisiert nur bei vorhandener Bewertung. |
| DEC-006 | Keine numerische Bewertung ohne ausreichende Informationsgrundlage. |
| DEC-007 | Unternehmen dürfen auch ohne bekannte Sponsoringhistorie bewertet werden, sofern andere konkrete Anhaltspunkte ausreichen; fehlende Nachweise sind offenzulegen. |

### 9.2 Offene fachliche und technische Entscheidungen

1. **Bewertungsqualität:** Welche Evidenzschwelle und Skala ermöglichen eine fachlich überprüfbare, faire Priorisierung verschiedener Rechtsformen? Die 0–100-Skala ist nicht kalibriert.
2. **Datenquellen:** Wie werden alle verfügbaren aktiven Registereinträge einer Gemeinde mittels LINDAS tatsächlich ermittelt und mit Zefix-IDs verknüpft?
3. **Aktualität:** Welche Fälle verlangen eine erneute Detailabfrage, wie werden Änderungen und Teilfehler nachweisbar protokolliert?
4. **Lokale KI:** Welche reale Zuverlässigkeit, Laufzeit und Hardwareanforderung hat das vorläufige Modell `qwen3:8b`?
5. **Rechts-/Nutzungsregeln:** Wie werden Quellenangaben und Datennutzungsbedingungen für beide Datenquellen technisch eingehalten?

Die Entscheidungen zu manuellen Förderstellen, vier Bewertungsstatus, PDF-Kontext, Streamlit und dateibasierter Speicherung sind bereits in [`04_MVP_Requirements.md`](04_MVP_Requirements.md) geklärt.

## 10. Geltungsstand und nächste Phase

**Freigabe:** Die Domain Analysis wurde im Projektgespräch freigegeben. Dieses Dokument enthält den heutigen fachlichen Kontext; die **führende aktuelle MVP-Abgrenzung** steht in [`04_MVP_Requirements.md`](04_MVP_Requirements.md). Frühere offene Fragen gelten nicht automatisch weiter, wenn sie dort entschieden wurden. Technische Schnittstellen- und KI-Qualitätsnachweise sind ausdrücklich offen. Die Konzeption beinhaltet **keine Implementierung**.

