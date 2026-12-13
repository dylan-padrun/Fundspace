# Fundspace v0.9.4 – Research & Analysis Separation

Status: freigegebener Implementierungsumfang, Release Candidate zur Abnahme.

## Arbeitsabläufe
- Recherche bleibt der fünfstufige Wizard. Meine Recherchen zeigt Registerdaten, Downloadfortschritt, Pause/Fortsetzen und manuelle Ergänzungen. Keine KI-Steuerung.
- Sidebar: neue Gruppe Analyse, Menü KI-Bewertungen. Vier native Schritte: gespeicherte Recherche wählen, Profil wählen, Umfang festlegen, bestätigen. Erreichte Schritte anklickbar; bei Änderung ungültige Folgeschritte zurücksetzen. Leere Aufträge sind nicht bewertbar. Bei fehlendem Profil Hinweis auf Vereinsprofile.
- Umfang: alle, unbewertete (inkl. aktuelle Fehler), veraltete, nur aktuelle fehlgeschlagene Bewertungen. Bei null ausgewählten Einträgen kein Start; vorhandene Ergebnisse können im Bestätigungsschritt ohne Inferenz angezeigt werden.
- Start ausschliesslich manuell und lokal, mit unveränderter KI-Servicefunktion und Schreibsperre des Import-Workers. Bei aktivem Import gesperrt. Auswahl und Profilversion vor Start neu prüfen. Fortschritt synchron wie zuvor; keine neue Pausefunktion und keine automatische Wiederaufnahme. Nach dem Lauf Ergebnisansicht mit sechs disjunkten Statuszahlen und Export.
- Keine Änderung der Bewertungsversion `fundraising-contact-v3-experimental`, Gewichte, Ausschlüsse, Historie, Registerlogik, Speicherschemata oder Zugangsdaten. Fachliche Kalibrierung bleibt eigenes Arbeitspaket. Agno nicht Bestandteil.

## Excel
Die native Streamlit-Download-Schaltfläche braucht bereitgestellte Daten. Deshalb wird das XLSX aus derselben lokalen Momentaufnahme wie die Tabelle beim Rendern vorbereitet. Ein Hash über Auftrag, Parameter, Snapshot und Profilidentität/Version verhindert erneutes Generieren bei unverändertem Stand. Pro Sitzung bleibt ein vorbereiteter Export im Cache. Bei Fehler kein Rückfall auf eine ältere Datei. Die Zeit der Vorbereitung wird angezeigt. Bei laufendem Import kann sich der Stand zwischen Anzeige und Download ändern; der Download bleibt eine konsistente Momentaufnahme und enthält alle gespeicherten Organisationen, unabhängig vom Suchfilter. Grössere geänderte Arbeitsstände können bei der Vorbereitung mehr CPU/RAM beanspruchen; Performance nicht gemessen. Keine Netzwerkabfrage. Sechs sichtbare Spalten und technische Blätter unverändert. Registerexport bewusst ohne Profilwerte; bewerteter Export ausschliesslich im Analysebereich mit explizitem Profil, keine Löschung alter Ergebnisse.

## Tests
Vor Änderung: 110 bestanden, ein Streamlit-Modul übersprungen. Danach: 116 Offline-Tests bestanden, ein Streamlit-Modul mit sechs Fällen nicht ausgeführt (Streamlit fehlt). Neue Tests: Auswahl-/Versionssperren, profilbezogene Umfangsfilter und Statuszahlen, Snapshot- und Profilwechsel, Fehler ohne alte Exportdatei, getrennte Routen und simulierte UI-Navigation samt explizitem KI-Start. Keine tatsächliche Ollama-Inferenz oder Live-Registerabfrage. Windows, reale Browserdarstellung, Fokus, Sidebar-Höhe und Downloadinteraktion noch nicht geprüft.
