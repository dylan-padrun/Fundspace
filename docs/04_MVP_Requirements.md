# 04 – MVP Requirements

> **Freigegebene Ergänzung zu FR-009:** Ollama bleibt voreingestellt. Eine optionale OpenAI API nutzt das eigene API-Projekt und dessen Abrechnung. Die KI-Bewertung wird manuell gestartet. OpenAI erhält den separat freigegebenen Textauszug für die gewählte Profilversion sowie Name, Rechtsform, Ort und Zweck der bestätigten Organisationen. Der Bestätigungsschritt nennt den Anbieter, das Modell, die möglichen Kosten und den maximalen Umfang. Anbieter und Modell werden je Bewertung dokumentiert. Die Abnahmefälle stehen in [Dokument 43](43_OpenAI_API.md).

> **Aktualisierung v0.9.22-rc.2:** Dieses historische Konzept bleibt als Entwicklungsgrundlage erhalten. Für die Bewertung, Kategorien, Datenhaltung und Exportdetails gelten die später freigegebenen Regeln in AGENTS.md, README.md und [Dokument 41](41_AI_Assessment_Optimisation_v0.9.22-rc.2.md). Frühere Score- und Vierkategorien-Entwürfe sind nicht mehr massgebend; SQLite ist der aktive Speicher.

**Projekt:** Fundraising Finder  
**Version:** 0.9 – konsolidierter Konzeptstand  
**Stand:** 28. November 2026  
**Dokumentstatus:** Phase 4 freigegeben; führende Anforderungsspezifikation des konsolidierten Arbeitsstands (technische Nachweise offen)  
**Grundlagen:** [`01_Problem_Statement.md`](01_Problem_Statement.md), [`02_Domain_Context.md`](02_Domain_Context.md), [`03_Process_Design.md`](03_Process_Design.md) und bestätigte spätere MVP-Entscheidungen. **Dieses Dokument ist führend** für Lieferumfang, FR/AK/BR/NFR; offene technische Machbarkeits- und Qualitätstests sind ausdrücklich gekennzeichnet.

## 1. Ziel und MVP-Grenze

Eine einzelne Person wählt Schweizer politische Gemeinden und auf Wunsch bestimmte **offizielle Handelsregister-Rechtsformen** aus, erfasst die dort verfügbaren aktiven Handelsregistereinträge, kategorisiert diese anhand ihrer tatsächlich gelieferten Rechtsform und kann die Einträge **sofort als Excel** ausgeben. Optional bewertet ein lokal betriebenes Ollama-Sprachmodell die Organisationen **im Kontext eines zuvor hochgeladenen Vereins-PDFs**. Für nicht durch das Handelsregister abgedeckte Förderstellen ist eine manuelle Ergänzung vorgesehen.

Die Software ist für mehrere gemeinnützige Vereine nutzbar; die Zauberlaterne Rapperswil-Jona dient als erster Anwendungsfall, nicht als hartcodierte Förderlogik. Registerdaten sind keine Liste bestätigter Sponsoren oder Förderzusagen. Eine explizit unbewertete Liste darf nicht als priorisierte Geldgeberliste ausgegeben werden.

## 2. Bestätigte Leitentscheidungen

1. **Quellen:** LINDAS für die regionale Ersterfassung; Zefix REST API für zusätzliche Registerdetails. Verfügbarkeit, Abdeckung, Nutzungsbedingungen und die belastbare Zuordnung über Gemeinde-IDs sind technisch noch zu verifizieren. Keine Zusicherung, dass eine Region durch die Quellen vollständig im Sinne *aller existierenden Organisationen* abgedeckt ist.
2. **Erfassung:** Grundsätzlich alle **verfügbaren aktiven** Handelsregistereinträge der ausgewählten Gemeinden, unabhängig von der Rechtsform. Auf Wunsch grenzt die Person vor dem Start die Rechtsformen über Checkboxen ein. **Alle** sind standardmässig aktiviert; keine fest programmierte Ausschlussliste.
3. **Kategorisierung:** Die offiziellen Rechtsformcodes und Bezeichnungen werden unverändert gespeichert und in der Ergebnisliste verwendet. Zusätzliche nutzerfreundliche Gruppierungen sind nur abgeleitete Informationen und keine Ersatzrechtsformen. Zweigniederlassungen werden nicht pauschal ausgeschlossen, sondern als solche erkennbar geführt.
4. **Gemeindeauswahl:** Durchsuchbare Mehrfachauswahl aus einem **amtlichen Gemeindeverzeichnis**; sichtbar sind Gemeindename und Kantonskürzel, interne eindeutige Identifikatoren (BFS-Nummern) bleiben im Normalbetrieb verborgen. Keine ungeprüften Freitextnamen an Datenquellen senden.
5. **Recherchesteuerung:** Ausschliesslich manuell starten, pausieren und nach Unterbruch **explizit manuell** fortsetzen. Fortschritt und bereits gespeicherte Daten über Neustarts erhalten. Vorhandene Daten schonend wiederverwenden.
6. **Vereinsprofile:** Mehrere Vereinsprofile dauerhaft lokal speichern; je Profil ein textlesbares PDF hochladen und später ersetzen. PDF nur für KI-Bewertung notwendig, **nicht** für regionalen Datenabruf oder unbewerteten Excel-Export. Bei PDF-Ersatz bisherige profilbezogene Bewertungen als veraltet kennzeichnen.
7. **Bewertung:** Optional, separat und manuell gestartet, mit **einem** lokal betriebenen Ollama-Modell als MVP-Zielbild. Das Vereins-PDF und belegte Angaben zur Organisation bilden die Bewertungsgrundlage. Keine kostenpflichtige externe KI-Laufzeit-API. Konkretes Modell und Eignung auf der Zielhardware erst nach technischem Test.
8. **Bewertungslogik:** Unterschiedliche Sachverhalte bei Unternehmen, Stiftungen und anderen Rechtsformen beachten; **keine starren Gewichtungen 50/30/20** festlegen. Ein allgemeines, anhand von Beispielen zu validierendes Bewertungsregelwerk ist erforderlich. Keine Bewertung ohne hinreichende konkrete Informationen; fehlende Sponsoringhistorie allein schliesst Unternehmen nicht aus.
9. **Ergebnisstatus:** «Nicht bewertet», «Bewertet», «Weitere Recherche erforderlich» und «Nicht geeignet»; nur «Bewertet» erhält einen Score. Begründung und Belegbezug sind erforderlich. Score-Skala und Qualitätsmassstab noch gesondert zu validieren (0–100 ist ein Vorschlag).
10. **Excel:** Jederzeit und unabhängig vom KI-Status exportieren, auch bei teilweise verarbeitetem Datenbestand; nur gespeicherte Einträge ausgeben und den Stand kenntlich machen. **Sechs Nutzspalten:** Organisation, Rechtsform / Typ, Ort, Zweck / Tätigkeit, Bewertung, Begründung. Ohne Score steht in «Bewertung» der zutreffende Status. Quellennennung und Datenstand müssen zusätzlich nachvollziehbar bleiben, ohne die sechs Nutzspalten zu erweitern.
11. **Manuelle Ergänzungen:** Öffentliche Förderstellen, die in Registerquellen nicht zuverlässig erfasst sind, und zusätzliche Förderinformationen können **manuell mit Quellenangabe** aufgenommen werden. Sie sind als solche erkennbar, aber in derselben Ergebnisliste sichtbar.
12. **Navigation:** Zwei zentrale Arbeitsansichten «Recherche» und «Ergebnisse» sowie «Vereinsprofile» und «Einstellungen». Progressive Offenlegung der Rechtsformauswahl: «Alle» standardmässig, detaillierte Checkboxen auf Wunsch.

## 3. Funktionale Anforderungen

| ID | Anforderung |
|---|---|
| **FR-001** | Vereinsprofile anlegen, auswählen, dauerhaft speichern, mit einem textlesbaren PDF versehen und PDF ersetzen; Änderungen wirken auf die Gültigkeit profilbezogener Bewertungen. |
| **FR-002** | Aktuelle politische Gemeinden aus offiziellem Katalog suchen und mehrere auswählen; Auswahl intern eindeutig über Gemeinde-ID speichern, Namen plus Kanton anzeigen. |
| **FR-003** | Offiziellen Rechtsformkatalog einlesen; standardmässig alle Rechtsformen auswählen und bei Bedarf mehrere einzelne per Checkbox wählen. Eine leere Auswahl kann keine Recherche starten. |
| **FR-004** | Gespeicherte Rechercheparameter vor Start zeigen und regionale aktive Handelsregistereinträge über LINDAS ermitteln; passende Zefix-Details kontrolliert ergänzen; originale Rechtsform, UID, Gemeinde, Herkunft und Abrufdatum speichern. |
| **FR-005** | Recherchen ausschliesslich auf ausdrücklichen Klick starten/fortsetzen, Bearbeitungsstand speichern und bei Fehler/Unterbruch ohne Verlust der erfolgreichen Ergebnisse wiederherstellen. |
| **FR-006** | Organisationen anhand stabiler Registeridentifikatoren deduplizieren; bei Zweigniederlassungen ihre Registeridentität und Beziehung zum Hauptsitz, sofern vorhanden, nicht ohne Beleg gleichsetzen. Datenbestände für weitere Vereinsprofile wiederverwenden. |
| **FR-007** | Eine gemeinsame Ergebnisliste anzeigen, die organisationsbezogene Rechtsform, Gemeinde, Zweck sowie den auf das gewählte Vereinsprofil bezogenen Bewertungszustand enthält. |
| **FR-008** | Fehlende Förderinformationen, öffentliche Förderstellen und weitere Kandidaten manuell mitsamt Art und Quellenbezug hinzufügen, ohne amtliche Originaldaten zu überschreiben. |
| **FR-009** | Optional eine KI-Bewertung für alle oder ausgewählte Organisationen manuell starten; das zum gewählten Verein gespeicherte PDF als Kontext verwenden; Bewertungen samt Begründung und verwendeten Quellen je Profil speichern. |
| **FR-010** | Bei fehlenden oder widersprüchlichen Informationen «Weitere Recherche erforderlich» ohne Score, bei belegtem Ausschluss «Nicht geeignet» ohne Score und ohne Bewertungsdurchlauf «Nicht bewertet» anzeigen; Scores nur für fundiert «Bewertet». |
| **FR-011** | Ergebnisse jederzeit als Excel-Datei mit **sechs Nutzspalten** exportieren, auch ohne Vereins-PDF oder KI-Bewertung; unvollständige Recherchen und fehlende Bewertungen kenntlich machen. |
| **FR-012** | Für eine bereits erfasste Region vorhandene Daten erkennbar wiederverwenden; erneute Aktualisierung nur nach ausdrücklicher Nutzeraktion vornehmen und Herkunft sowie Aktualität dokumentieren. |

## 4. Akzeptanzkriterien – fachlicher Entwurf

| ID | Bezug | Prüffall und erwartetes Ergebnis |
|---|---|---|
| **AK-001** | FR-002 | Die Eingabe eines Gemeindeteils im Suchfeld zeigt nur Treffer aus dem gültigen amtlichen Katalog; jeder Treffer enthält Name und Kanton. Freitext allein gilt nicht als Auswahl. |
| **AK-002** | FR-002 | Zwei ausgewählte Gemeinden werden separat angezeigt; die Anwendung speichert ihre eindeutigen amtlichen IDs. Bei Mehrdeutigkeit wird keine Gemeinde stillschweigend angenommen. |
| **AK-003** | FR-003 | Ohne manuelle Änderung werden **alle** vom geladenen Katalog verfügbaren Rechtsformen berücksichtigt; jede kann über Checkboxen abgewählt werden. |
| **AK-004** | FR-004 | Eine Abfrage zu einer Testgemeinde verarbeitet die ausgewählten Rechtsformen und markiert Einträge mit ursprünglichem Rechtsformcode, Quelle und Abrufdatum. Unerwartete Codes gehen nicht stillschweigend verloren. |
| **AK-005** | FR-004/006 | Derselbe UID-identifizierte Registereintrag wird bei wiederholtem Import nicht doppelt gespeichert. Zweigniederlassungen werden nicht ohne Prüfung mit dem Hauptsitz zusammengeführt. |
| **AK-006** | FR-005 | Nach Abbruch und Neustart bleiben gespeicherte Einträge erhalten; ohne Klick «Fortsetzen» beginnen keine weiteren Datenabfragen. |
| **AK-007** | FR-001/009 | Ein Vereinsprofil mit lesbarem PDF kann für die KI-Bewertung genutzt werden; ohne PDF ist der reine Datenabruf samt Excel-Export möglich. |
| **AK-008** | FR-001 | Nach Ersatz des PDFs werden ältere Bewertungen dieses Profils als veraltet erkennbar; Bewertungen anderer Profile bleiben unberührt. |
| **AK-009** | FR-009/010 | Vor manueller KI-Aktion besteht kein Score. Das Modell erhält Vereinskontext und belegte Organisationsinformationen; die Ergebnisvalidierung verhindert unzulässige Status/Score-Kombinationen. |
| **AK-010** | FR-010 | Ein Fall mit nicht ausreichenden Informationen wird nicht künstlich bepunktet; fehlende Sponsoringhistorie führt nicht automatisch zur Einstufung «Nicht geeignet». |
| **AK-011** | FR-011 | Der Export direkt nach einem Import enthält sechs Nutzspalten; alle Einträge ohne KI-Bewertung tragen in «Bewertung» «Nicht bewertet», ohne Zahl. |
| **AK-012** | FR-011 | Nach Bewertung einer Teilmenge enthält dieselbe Exportform bewertete, unbewertete, nicht geeignete und rechercherelevante Einträge. Fehlende Scores werden nicht als null interpretiert. |
| **AK-013** | FR-011 | Bei einem unvollständigen Import kann nur der gespeicherte Teil exportiert werden; der unvollständige Datenstand ist eindeutig markiert. |
| **AK-014** | FR-008 | Eine manuell erfasste öffentliche Förderstelle ist in der Ergebnisliste enthalten und klar von amtlichen Registereinträgen unterscheidbar. |
| **AK-015** | FR-012 | Das Wechseln des aktiven Vereins führt nicht von selbst zu einer erneuten LINDAS-/Zefix-Abfrage; profilbezogene Bewertungen werden nicht verwechselt. |
| **AK-016** | FR-001 | Ein gescanntes PDF ohne extrahierbaren Text wird als nicht verwendbar für die Bewertung gemeldet; kein scheinbar erfolgreiches Profil ohne Textgrundlage. |

**Technische Testfälle und Referenzdatensätze sind vor Implementierungsfreigabe zu ergänzen.** Die tatsächliche Abdeckung der regionalen LINDAS-Abfrage ist eine explizite Verifikationsaufgabe, kein bereits bestandener Akzeptanztest.

## 5. Geschäftsregeln und Datenqualitätsgrenzen

- **BR-001 – Quellenbezogene Klassifikation:** Der offizielle Rechtsformwert ist die Quelle der Klassifikation; die KI ersetzt ihn nicht. Abgeleitete Kategorien dürfen keine amtliche Rechtsform vortäuschen.
- **BR-002 – Registrierung ist keine Förderfähigkeit:** Die Existenz und der Zweck eines Handelsregistereintrags begründen weder Sponsoringbereitschaft noch Annahme von Fördergesuchen.
- **BR-003 – Evidenz:** Bewertungen benötigen nachvollziehbare konkrete Informationen; sonst «Weitere Recherche erforderlich». Eindeutige Ausschlussgründe führen zu «Nicht geeignet» mit Begründung.
- **BR-004 – Unternehmenssponsoring:** Das Fehlen bekannter Sponsoringhistorie ist für sich genommen kein Ausschluss. Zusätzliche belastbare Indizien sind für einen Score nötig.
- **BR-005 – Bewertungsprofil:** Eine Bewertung gilt ausschliesslich für den betreffenden Verein und die verwendete Version seines PDFs. Sie ist keine Zusage und keine automatisch belegte Erfolgswahrscheinlichkeit.
- **BR-006 – Datenherkunft:** Amtliche Registerwerte, manuelle Ergänzungen und KI-Einschätzungen werden getrennt gespeichert; Quelle, Zeitpunkt und erkennbare Veränderung bleiben nachvollziehbar.
- **BR-007 – Export:** «Nicht bewertet» ist nicht «0 Punkte»; die Spalte «Bewertung» zeigt den Score **oder** den Status. Ein Export während einer unvollständigen Recherche ist entsprechend zu kennzeichnen.
- **BR-008 – Gemeindeidentität:** Für die Abfrage sind verifizierte offizielle IDs massgebend, nicht ähnliche Postorte, Ortsteile, Postleitzahlen oder frei eingegebene Namen.
- **BR-009 – Datenquellengrenze:** «Alle» bedeutet alle **von der genutzten Registerquelle verfügbaren, innerhalb der gewählten Kriterien liegenden** aktiven Einträge, nicht sämtliche juristischen und sonstigen Organisationen der Schweiz.

## 6. UX-Konzept für den MVP

**Hauptbereiche:**

- **Recherche:** Gemeinde(n) suchen und per Autovervollständigung auswählen; optional «Rechtsformen» ausklappen und Checkboxen ändern; Zusammenfassung der Suchparameter; explizit «Recherche starten».
- **Ergebnisse:** Fortschritt, Fehlermeldungen, gespeicherte Organisationen und vier Bewertungsstatus; getrennte Aktionen «Mit KI bewerten» und «Excel exportieren». Export bleibt bei unbewerteten Daten verfügbar.
- **Vereinsprofile:** Profile anlegen/wechseln, PDF hochladen/ersetzen, Lesbarkeit anzeigen; ein fehlendes PDF ist nur für KI-Bewertung relevant.
- **Einstellungen:** Zefix-Zugang, Datenaktualisierung und lokales KI-Modell, soweit im MVP technisch erforderlich.

**Sichtbare Gemeindeinformation:** «Name (Kanton)»; interne BFS-Nummern in der Standardoberfläche nicht anzeigen. Treffer müssen aus einem gültigen amtlichen Gemeindekatalog stammen. Für unbekannte historische Ortsteile wird keine automatische Zuordnung behauptet.

**Vor dem Start:** Die Oberfläche zeigt Anzahl und Namen der ausgewählten Gemeinden sowie «alle» oder die konkreten ausgewählten Rechtsformen. Ein leerer oder mehrdeutiger Auftrag darf nicht starten. Fortsetzungsaktionen erscheinen nur für gespeicherte unterbrochene Aufträge.

**Während der Recherche:** Fortschritt mit bereits bearbeiteten Datensätzen und Fehlern; wenn die endgültige Gesamtzahl noch unbekannt ist, keine fiktive Prozentzahl anzeigen. Bei Teil-Export ausdrücklich «unvollständiger Datenstand» ausweisen.

**Kein Pflicht-Onboarding für den reinen Registerdump:** PDF, KI-Modell und Förderprofil sind für die Ersterfassung nicht erforderlich.

## 7. Excel-Export: sechs Nutzspalten

| Reihenfolge | Spalte | Inhalt |
|---|---|---|
| 1 | **Organisation** | Amtlicher oder manuell erfasster Name |
| 2 | **Rechtsform / Typ** | Amtliche Rechtsformbezeichnung; bei manuell erfassten Förderstellen kenntlich gemachter Typ |
| 3 | **Ort** | Gemeinde, bei Bedarf Kantonskürzel zur Eindeutigkeit |
| 4 | **Zweck / Tätigkeit** | Verfügbare Registerbeschreibung oder dokumentierte manuelle Beschreibung |
| 5 | **Bewertung** | Nur bei «Bewertet» ein numerischer Score; sonst zutreffender Status |
| 6 | **Begründung** | KI-Begründung bei ausgeführter Bewertung oder dokumentierter Grund für weiteren Recherchebedarf/Ausschluss, andernfalls leer |

Bei vorhandenen Bewertungen werden diese bevorzugt nach absteigendem Score angeordnet; Statusfälle bleiben enthalten. **Der Datenstand, verwendete Suchparameter und erforderliche Quellenangaben** müssen im exportierten Dokument nachvollziehbar enthalten sein, ohne zusätzliche Nutzspalten vorzugeben (beispielsweise in einem kleinen separaten Informationsblatt; die genaue Umsetzung ist in Phase 5/6 zu bestimmen).

## 8. Nichtfunktionale Anforderungen

| ID | Anforderung |
|---|---|
| **NFR-001** | Lokaler, für eine Person verständlicher Betrieb ohne verpflichtende zusätzliche kostenpflichtige APIs, Abonnements oder Cloud-KI. |
| **NFR-002** | Persistente Daten und nachvollziehbare Zustände bei Programmabbruch, Fehler und Wiederaufnahme; keine stillen Datenverluste. |
| **NFR-003** | Schonender Umgang mit LINDAS/Zefix; keine unnötige regelmässige Massenabfrage; Zwischenspeicherung, kontrollierte Wiederholungen und beachtete Nutzungsbedingungen. |
| **NFR-004** | Sichere lokale Speicherung von Zugangsdaten; keine Secrets in Protokollen oder Excel. |
| **NFR-005** | Nachvollziehbare Quellen-, Modell- und Profilversion für KI-Bewertungen sowie sichtbarer Gültigkeitsstatus bei aktualisiertem Profil. |
| **NFR-006** | Gemeindewahl und Rechtsformfilter für Personen ohne technische Kenntnis verständlich; Fehler vor dem Start erkennen. |
| **NFR-007** | Bei fehlendem PDF-Text, API-Ausfall oder KI-Ausfall eine verständliche Meldung und ein sicherer Wiederanlauf. |

Ohne Benchmark sind keine festen Bearbeitungszeiten oder Mindest-Tokens/s vereinbart.

## 9. Nicht Bestandteil des MVP

- Benutzerkonten, Benutzerrollen oder parallele Mehrbenutzerarbeit.
- Automatischer Nachtdienst für Registerabfragen oder automatische Wiederaufnahme beim Öffnen.
- Externe kostenpflichtige KI-API oder ChatGPT-Abonnement als Programmierschnittstelle.
- Automatische flächendeckende Webrecherche nach Sponsoringaktivitäten/Förderprogrammen.
- OCR für reine Bild-/Scan-PDFs.
- Zwei- oder mehrstufige KI-Modellpipeline als Pflichtbestandteil.
- Automatischer Versand von Sponsoringbriefen, Gesuchen oder Nachfassaktionen.
- Zusage, dass nicht eingetragene Vereine oder alle öffentlichen Förderstellen über Handelsregisterquellen importiert werden.

## 10. Offene Punkte und Prüfaufträge

1. **LINDAS-Datenmodell und Abfrage:** Amtliche Sitzgemeinde-IDs, Rechtsform-IDs, Status und Umfang der gelieferten Registereinträge müssen praktisch geprüft werden. Prüfung, ob die Filter serverseitig möglich sind oder nach Ersterfassung lokal anzuwenden sind.
2. **Rechtsformkatalog:** Relevante Zefix-Codes, historische Varianten und Darstellung von Zweigniederlassungen anhand der tatsächlichen API-Daten verifizieren; keine vollständige Code-Liste erfinden.
3. **Gemeindekatalog:** Quelle, Aktualisierung und Behandlung von Gemeindefusionen sowie Zuordnung zu LINDAS/Zefix verbindlich klären.
4. **Bewertungsskala:** 0–100 ist bislang ein Vorschlag. Einheitliche Priorisierung über verschiedene Organisationstypen benötigt einen überprüfbaren Bewertungsrahmen; der freie PDF-Kontext allein liefert noch keine konsistenten Scores.
5. **Mindestbelege und Bewertungsqualität:** Regeln für ausreichend konkrete Informationen, begründete Ausschlüsse und ein kleines manuell geprüftes Referenzset entwickeln; Halluzinationen und ungeeignete Scheingenauigkeit abfangen.
6. **KI-Laufzeit:** Lokales Ollama-Modell, Speicherbedarf und Laufzeit auf RTX 3070 mit tatsächlicher RAM-Ausstattung prüfen. Bei KI-Ausfall bleiben Registerdump und Export nutzbar.
7. **Recherchestatus:** Konkrete Behandlung von Teilfehlern, Wiederholungen, Versionen und Aktualisierung gespeicherter Datensätze im Design spezifizieren.
8. **Exportmetadaten:** Quellennennung, Datum/Erfassungsstand und Herkunft gemäss Bedingungen der genutzten Quellen ergänzen, ohne die sechs Nutzspalten zu vergrössern.

## 11. Abnahmedurchstich (Vorschlag)

1. Neue Recherche mit zwei gültigen Gemeinden, **allen** Rechtsformen beginnen; Vorabübersicht zeigt Namen/Kantone.
2. Zweite Recherche mit gezielt angekreuzten Rechtsformen; Resultate bleiben entsprechend den Quellendaten eingegrenzt.
3. Datenabruf mit LINDAS/Zefix kontrollieren; Originalrechtsform, UID, Quellenangaben und Duplikatvermeidung prüfen.
4. Recherche unterbrechen, Anwendung schliessen und erneut öffnen; gespeicherte Ergebnisse bleiben, kein automatischer Weiterlauf.
5. Ohne PDF und ohne KI eine Excel-Datei mit sechs Nutzspalten erzeugen; alle Einträge sind unbewertet, ein Teilstand ist als solcher erkennbar.
6. Vereinsprofil inklusive textlesbarem PDF einrichten; KI-Bewertung bewusst für eine Teilmenge starten.
7. Bewerte, ungeeignete, noch nicht bewertete und informationsarme Fälle anhand eines festgelegten Referenzsets prüfen; die jeweiligen Status und leer bleibende Scores kontrollieren.
8. Eine weitere Excel-Datei exportieren; Sortierung, Status, Begründungen und Quellennennung prüfen.
9. PDF ersetzen; bestehende Bewertungen des Vereins werden als veraltet markiert, anderer Verein bleibt unberührt.
10. Öffentliche Förderstelle manuell mit Quelle erfassen und im gemeinsamen Ergebnis anzeigen.

**Freigabe der Phase 4:** Im Projektgespräch bestätigt. Die fachlichen Kernfunktionen sind testbar beschrieben; technische Prüfungen und noch nicht validierte Bewertungsparameter bleiben als offene Nachweise ausgewiesen. Diese Freigabe ist **keine** Implementierungs- oder Produktivfreigabe.

## 12. Änderungen gegenüber v0.1

- Amtliche Gemeindeliste mit suchbarer Mehrfachauswahl und intern verwendeten IDs.
- Amtliche Rechtsformen statt festgelegter vier Organisationstypen; alle standardmässig ausgewählt, Filter per Checkbox.
- Unabhängiger Registerdump mit optionaler KI und separatem jederzeitigen Excel-Export.
- Vereinsprofil via PDF, Lesbarkeitsprüfung und Kennzeichnung veralteter Bewertungen.
- Sechs vereinbarte Exportspalten.
- Schlankes UX-Konzept mit zwei Arbeitsansichten und zwei Verwaltungsansichten.
- Manuelle Erfassung öffentlicher Förderstellen bestätigt.
- Trennung zwischen bestätigter fachlicher Absicht und noch zu testenden Quellen-/Bewertungsdetails.

**Keine Implementierung oder externe Datenabfrage Bestandteil dieses Dokuments.**
