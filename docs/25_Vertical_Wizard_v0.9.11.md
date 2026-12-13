# Fundspace v0.9.11 – Vertical Wizard & UI Refinement (Release Candidate)

## Freigegebener Umfang
Die freigegebene Variante B verbindet die horizontale Hauptnavigation mit einer vertikalen Schrittnavigation in den beiden Wizards. Die linke Karte dient ausschliesslich der Orientierung; rechts erscheint eine einzige fachliche Aufgabe. Recherche: fünf Schritte; KI-Bewertung: sieben Schritte. Native Schaltflächen erlauben Sprünge zu bereits erreichten Schritten; noch nicht freigegebene Schritte bleiben gesperrt. Eine übersprungene KI-Verarbeitung wird als solche angezeigt. Während laufender KI-Verarbeitung bleiben Schrittsprünge gesperrt. Navigation löst keine externen Abrufe oder Modellinferenz aus.

## Gestaltung
Grosszügigere Kopfzeile (mindestens 104 CSS-px), Fussleiste (mindestens 80 CSS-px), Wortmarke 40 px, Seitentitel 36 px, Kartentitel 24–30 px, regulärer Text 17 px, Hinweise 15 px. Navy, Blau und die bestehenden Kontrastfarben bleiben; Arbeitsfläche hellgrau #F1F5F9, weisse Karten. Kompakte Hauptnavigation, Recherche-Laschen und Systemstatus. Zentrierter Formularbereich bis 1600 CSS-px, Spaltenverhältnis 1:2,7; breite Ergebnistabellen bleiben ausserhalb der Formbreitenbegrenzung. Schmale Wizard-Ansichten stapeln die beiden Spalten. Kopf-/Fusszeile dürfen umbrechen und wachsen; keine Überdeckung. Keine neuen erklärenden Texte aus der Bildvorlage übernehmen: die 16 freigegebenen Hinweise und situativen Meldungen bleiben.

## Rechtsformauswahl (zusätzliche Nutzerfreigabe)
Bei einer neuen Recherche sind keine Rechtsformen vorausgewählt. Alle amtlichen Katalogeinträge bleiben als Chips sichtbar. Einzelne Chips oder «Alle auswählen» aktivieren die gewünschte Auswahl; «Auswahl aufheben» leert sie. Mindestens eine Rechtsform ist erforderlich, auch bei einem direkten Sprung zur Trefferzahl. Änderungen invalidieren frühere Trefferzahlen und Bestätigungen. Beim Zurückgehen oder Wechsel des Arbeitsbereichs bleibt eine laufende Auswahl erhalten. Nach erfolgreichem Downloadstart werden die Rechtsform-Sessionwerte für die nächste Recherche zurückgesetzt. Eine ausdrückliche Katalogaktualisierung setzt die Auswahl ebenfalls zurück. Gespeicherte Recherchen bleiben unverändert. Bei vollständiger Auswahl bleibt die bisherige Semantik ohne Rechtsformfilter bestehen.

## Qualitätssicherung und Grenzen
161 Offline-Tests bestanden, ein Streamlit-Modul übersprungen (Streamlit nicht installiert; sieben Fälle). Tests prüfen gemeinsame vertikale Navigation, Schrittfreigaben, leere Rechtsformauswahl, Einzel- und Gesamtauswahl, Invalidierung, Erhalt unveränderter Auswahl und Rücksetzung nach Downloadstart. Keine echten Registerabfragen oder Modellinferenz. Keine neuen Abhängigkeiten. Die tatsächliche CSS-/Browserdarstellung, Tastaturbedienung, responsive Ansicht und Windows-Abnahme bleiben offen. Schematische Designvorschau ist kein Browsernachweis.

## Unverändert
Bewertungsregelwerk, lokale Speicherung, Excel-Format, Schnittstellenschutz, Registerdienste, Installations- und Startskripte. Die 16/24 Hinweistexte aus v0.9.10 bleiben freigegeben. Keine neue Funktion ausserhalb der bestätigten UI-Änderungen.
