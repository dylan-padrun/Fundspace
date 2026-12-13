# 01 – Problem Statement

**Projekt:** Fundraising Finder  
**Dokumentstatus:** Phase 1 freigegeben; für das Gesamtpaket konsolidiert (technische Nachweise offen)  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Phase:** 1 – Business Analysis

## 1. Ausgangslage

Verantwortliche für das Fundraising gemeinnütziger Vereine recherchieren potenzielle Geldgeber wie Förderstiftungen und Unternehmen. Dazu suchen sie beispielsweise im Schweizer Handelsregister nach Organisationen einer Region, lesen eingetragene Zweckbeschreibungen, recherchieren gegebenenfalls weitere Förderinformationen und beurteilen, ob eine Anfrage sinnvoll ist. Die Ergebnisse werden für die weitere Bearbeitung in Listen zusammengetragen.

**Erster Anwendungsfall:** der gemeinnützige Kulturverein **Die Zauberlaterne Rapperswil-Jona**, der Kindern im Alter von 6 bis 12 Jahren Filmbildung und kulturelle Teilhabe ermöglicht. Das Projekt soll jedoch **nicht auf diesen Verein beschränkt** sein.

Bislang existiert **kein Prototyp** des Fundraising Finders. Die Konzeptionsphase dient der fachlichen und technischen Vorbereitung; eine Implementierung erfolgt erst in einem gesonderten Schritt.

## 2. Problemstellung

Die heutige Recherche ist zeitaufwendig und repetitiv. Organisationen müssen einzeln gefunden und auf ihre potenzielle Eignung untersucht werden. Die verwendeten Informationen, Beurteilungskriterien und Begründungen sind dabei nicht ohne Weiteres einheitlich nachvollziehbar oder für weitere Vereine wiederverwendbar.

Ein weiterer fachlicher Unterschied ist zu beachten: Der im Handelsregister eingetragene **Stiftungszweck** kann Hinweise auf eine Förderausrichtung enthalten. Der **Unternehmenszweck** einer AG oder GmbH beschreibt in der Regel deren Geschäftstätigkeit und belegt **keine Sponsoring- oder Spendenbereitschaft**. Auch ein passender Stiftungszweck ist keine Zusage, dass Gesuche angenommen werden.

## 3. Projektziel

Der **Fundraising Finder** soll für gemeinnützige Vereine eine strukturierte Recherche und erste Priorisierung potenzieller Geldgeber ermöglichen. Die Anwendung soll relevante Organisationsdaten erfassen, mit dem jeweils ausgewählten Vereinsprofil abgleichen, Ergebnisse nachvollziehbar begründen und als Excel-Liste für die manuelle Fundraising-Arbeit bereitstellen.

Das Ergebnis ist eine **Entscheidungsunterstützung**, keine automatische Förderzusage und keine verbindliche Aussage über Förderbereitschaft. Über eine Kontaktaufnahme entscheidet die verantwortliche Person selbst.

## 4. Zielgruppe und Nutzung

- **Primärer Nutzer im MVP:** eine einzelne Person, die Fundraising für einen oder mehrere gemeinnützige Vereine betreibt.
- **Erster Praxiseinsatz:** Die Zauberlaterne Rapperswil-Jona.
- **Übertragbarkeit:** Andere gemeinnützige Vereine sollen über eigene Profile mit jeweils anderen Tätigkeiten, Zielgruppen, Förderthemen und Suchregionen unterstützt werden können.
- **Arbeitsmittel:** eine aufbereitete, priorisierte Excel-Liste für die nachgelagerte manuelle Recherche und Ansprache.

## 5. Erwarteter fachlicher Nutzen

1. Weniger wiederholte Einzelsuchen nach potenziellen Geldgebern.
2. Einheitlichere und erklärbare Vorauswahl statt rein subjektiver Ad-hoc-Beurteilungen.
3. Wiederverwendung einmal erfasster Organisationsdaten für mehrere Vereinsprofile, ohne unnötige Registerabfragen.
4. Strukturierte Übergabe der Ergebnisse in eine Excel-Datei, um weitere Recherchen und Kontaktaufnahmen zu planen.
5. Sichtbare Unsicherheit bei fehlenden Zwecktexten, ungeklärter Förderpraxis oder widersprüchlichen Informationen.

**Noch nicht definiert:** messbare Zeitersparnis, Zielgrösse einer Trefferquote oder andere Leistungskennzahlen. Diese werden nicht vorweggenommen.

## 6. Bestätigte fachliche Entscheidungen

| ID | Entscheidung | Status |
|---|---|---|
| DEC-001 | Die Lösung soll **für verschiedene gemeinnützige Vereine konfigurierbar** sein; die Zauberlaterne Rapperswil-Jona ist der erste Anwendungsfall. | Bestätigt |
| DEC-002 | **Mehrere Vereinsprofile** sollen dauerhaft gespeichert werden und auswählbar sein. | Bestätigt |
| DEC-003 | Der MVP ist eine **Einzelbenutzer-Anwendung**. Es ist keine Mehrbenutzer- oder Rollenverwaltung erforderlich. | Bestätigt |

Diese ursprünglichen Entscheidungen definieren die fachliche Ausrichtung; der inzwischen bestätigte Technologie-Stack, das Datenmodell und der MVP-Funktionsumfang werden in den späteren Dokumenten festgelegt.

## 7. Bestätigtes MVP-Zielbild und fachliche Grenzen

Der inzwischen bestätigte MVP-Umfang steht verbindlich in [`04_MVP_Requirements.md`](04_MVP_Requirements.md). Das ursprüngliche Ziel einer vollständigen Rangliste wurde um einen **unbewerteten Registerexport als eigenständig nutzbaren Kern** ergänzt.

- Schweizer politische Gemeinden über eine amtliche, durchsuchbare Auswahlliste bestimmen (Gemeindename und Kanton sichtbar; amtliche IDs intern).
- Vor der Recherche beliebige amtliche Handelsregister-Rechtsformen per Checkbox auswählen; **alle** sind standardmässig aktiviert.
- Verfügbare aktive Registereinträge über **LINDAS** regional ermitteln und ihre Detailangaben ergänzend über **Zefix PublicREST** abrufen; die technische Vollständigkeit ist noch nicht nachgewiesen.
- Erfasste Organisationen im lokalen Arbeitsstand mit ihren offiziellen Rechtsformen und Quellen speichern, Dubletten vermeiden und einen Import nur bewusst starten bzw. fortsetzen.
- Eine Excel-Datei mit sechs sichtbaren Nutzspalten **ohne Vereinsprofil oder KI** jederzeit exportieren.
- Optional pro Verein ein textlesbares PDF als Beurteilungskontext hinterlegen und eine lokal betriebene **Ollama**-KI manuell zur Einschätzung starten.
- Manuelle Förderinformationen und öffentliche Förderstellen ergänzen; amtliche Originaldaten und eigene Bewertungen trennen.

Eine tatsächliche Sponsoringbereitschaft oder Förderzusage darf nicht aus dem Registerzweck behauptet werden. Ohne hinreichende Evidenz bleibt der numerische Score leer.

## 8. Abgrenzung des MVP

Für den bestätigten MVP **nicht vorgesehen**:

- Automatisches Versenden von Fördergesuchen oder E-Mails.
- Vollständiges CRM und Verwaltung bestehender Sponsorbeziehungen.
- Benutzerkonten, Benutzerrollen oder parallele Nutzung durch mehrere Personen.
- Automatische Entscheidungen über tatsächliche Förderzusagen.

Diese Abgrenzung wurde in der MVP-Anforderungsspezifikation bestätigt. Weitere Ausschlüsse stehen in [`04_MVP_Requirements.md`](04_MVP_Requirements.md).

## 9. Rahmenbedingungen und bekannte externe Informationen

- **Zefix-Zugang:** Zum ursprünglichen Gesprächsstand lag eine Rückmeldung des Bundesamts für Justiz zum kostenlosen, nutzergebundenen Zugang mit Basic Authentication vor. Eine tatsächliche Freischaltung und ein Funktionstest sind nicht belegt und gehören zu WP-00/WP-01.
- **Nutzungsgrenzen:** Bei Weiterverwendung sind Quellenangaben und Veränderungen an Originaldaten kenntlich zu machen. Die Angaben sind ohne Gewähr und nicht rechtsverbindlich. Regelmässige Massenabfragen sollen vermieden werden; eine fixe amtlich bestätigte Anfragequote ist nicht bekannt.
- **Grössenordnung:** Die einmalig diskutierten etwa 1'000 API-Abfragen sind lediglich eine Schätzung, keine Freigabe oder technische Begrenzung.
- **Kosten:** Kein zusätzliches kostenpflichtiges KI-API-Abonnement; das bestehende ChatGPT-Abonnement ist keine Laufzeit-API.
- **Betrieb:** Lokale Browseroberfläche mit Python/Streamlit, Excel/Arbeitsdateien statt relationaler Datenbank und optionaler lokaler Ollama-Bewertung sind inzwischen **bestätigte Architekturentscheidungen**. Die Zielumgebung ist noch nicht praktisch geprüft.
- **Sicherheit:** Zefix-Zugangsdaten gehören nicht in Code, Exporte oder Protokolle. Für Windows ist die Speicherung im Credential Manager vorgesehen.
- **Projektstand:** Es existiert noch **kein implementierter Prototyp**. Die Konzeption ist von der später gesondert freizugebenden Entwicklung zu trennen.

## 10. Offene Fragen für die folgenden Phasen

Die früheren Fragen nach Datenquelle, PDF-Pflicht, Architektur, Speicherform und Nutzerführung wurden in späteren Phasen beantwortet. **Tatsächlich offen** bleiben insbesondere:

1. Verifizierbare regionale LINDAS-Abfrage samt Aktivstatus, amtlichen Gemeinde- und Rechtsformcodes, UID und Zefix-Detailabruf (WP-01).
2. Nachweis der tatsächlichen Zefix-Freischaltung und der aktuellen Nutzungsbedingungen (WP-00/WP-01).
3. Fachlich überprüfbare Evidenzschwelle und vergleichbare Bewertungsskala (0–100 ist noch nicht validiert), speziell bei Unternehmen mit unbekannter Sponsoringhistorie (vor WP-06).
4. Nutzbarkeit und Qualitätsmessung von `qwen3:8b` auf dem tatsächlichen PC sowie Umgang mit Modellfehlern (WP-06).
5. Sicherer Export und Wiederanlauf mit den Dateiformaten sowie Integrität und Quellenkennzeichnung (WP-02/WP-05).

Führende Referenzen: [`04_MVP_Requirements.md`](04_MVP_Requirements.md), [`06_Technical_Architecture.md`](06_Technical_Architecture.md) und [`07_Implementation_Plan.md`](07_Implementation_Plan.md).

## 11. Fachlicher Erfolg und Freigabe

Die erste Produktversion ist aus fachlicher Sicht dann sinnvoll, wenn eine Einzelperson **mehrere dauerhaft gespeicherte Vereinsprofile** verwenden und auf deren Grundlage eine nachvollziehbare, für die weitere Fundraising-Arbeit nutzbare Liste potenzieller Geldgeber erstellen kann. Konkrete Abnahmekriterien und Testfälle sind in [`04_MVP_Requirements.md`](04_MVP_Requirements.md) dokumentiert.

**Freigabestand:** Die Ausgangsanalyse und DEC-001 bis DEC-003 sind freigegeben; spätere fachliche Festlegungen werden ausschliesslich durch die führende Anforderungsspezifikation verbindlich bestimmt. Nicht verifizierte technische Punkte bleiben offen.

## 12. Quellenbasis

- AI Software Project Playbook, Version 1.3 (vom Nutzer bereitgestellt): Vorgehen und Dokumentationsanforderungen.
- Pflichtenheft Fundraising / `Cc_4-Fundraising.pdf`: Aufgaben der lokalen Mittelbeschaffung und Pflege der Geldgeberliste.
- Präsentationsdossier Rapperswil, Saison 2025–2026: lokaler Anwendungsfall und Filmbildungskonzept.
- Strategie des Dachvereins 2025–2027: Bildung, kulturelle Teilhabe und Zugänglichkeit.
- Vom Nutzer im Chat bereitgestellte E-Mail des Bundesamts für Justiz: API-Zugang und Nutzungsbedingungen.
- Im bisherigen Chat bestätigte Entscheidungen DEC-001 bis DEC-003.

Die genannten Unterlagen dienen der fachlichen Orientierung; konkrete Schnittstelleneigenschaften und die technische Machbarkeit sind in den folgenden Projektphasen gesondert zu prüfen.
