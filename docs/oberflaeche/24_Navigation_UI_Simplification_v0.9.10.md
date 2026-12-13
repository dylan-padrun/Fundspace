# Fundspace v0.9.10 – Navigation & UI Simplification (Release Candidate)

## Freigegebener Umfang
Die obere Navigation ersetzt die Sidebar. Hauptbereiche Recherche und KI-Bewertungen; Vereinsprofile und Einstellungen als kompaktere Verwaltung rechts. Recherche besitzt zwei untergeordnete Laschen: Neue Recherche und Meine Recherchen. Beim Wechsel zurück zur Recherche öffnet sich die letzte gewählte Lasche. Der Systemstatus und die Version stehen in einer horizontalen Fussleiste im normalen Dokumentfluss. Auf schmalen Fenstern können Navigation und Status umbrechen. Keine fixierte Überlagerung des Arbeitsbereichs. Die Vorschau des nächsten Wizard-Schritts aus dem Designbild wird nicht übernommen: eine Aufgabe je Ansicht bleibt verbindlich.

## Rechtsformen
Native anklickbare Schaltflächen, als Chips gestaltet; ausgewählt blau mit Häkchen, nicht ausgewählt weiss mit sichtbarem Rand. Alle amtlichen Einträge aus dem lokal gespeicherten Katalog, keine hartcodierte Liste. Standardmässig alle ausgewählt. «Alle auswählen» und «Auswahl aufheben», Anzahl der Auswahl, mindestens eine Rechtsform erforderlich. Auswahl anhand der amtlichen UID und in Katalogreihenfolge. Änderung invalidiert Trefferzahl und Bestätigung; unveränderte Auswahl erhält sie. Wenn alle ausgewählt sind, bleibt die bisherige Semantik «Alle Rechtsformen» (kein Rechtsformfilter) bestehen. Keine Abrufe durch Auswahl, Navigation oder Anzeige.

## Freigegebene Hinweistexte
16 behalten: R04, R08, R11, M02, M03, M04, K05, X01, X02, V01, E02, E03, E04, E05, E06, E07.

24 entfernen: R01, R02, R03, R05, R06, R07, R09, R10, R12, R13, R14, R15, M01, M05, M06, K01, K02, K03, K04, K06, K07, K08, V02, E01.

Die Texte entsprechen der bisherigen Liste; die vorhandenen längeren Fassungen der beibehaltenen Hinweise bleiben unverändert. Fehler, Warnungen, leere Zustände, Erfolgs- und Fortschrittsanzeigen, Feldnamen und Auswahlzahlen bleiben erhalten. Der doppelt gerenderte Hinweis K06 wurde in beiden Zweigen entfernt. V02 entfällt; Profilnamen bleiben als Überschriften. Der Hinweis bei einer leeren Rechercheliste verweist neu auf die obere Lasche.

## Unverändert
Bewertungsregelwerk, Modell, Excel, Registerdienste inklusive Schnittstellenschutz, Datenhaltung und Startskripte. Fünf Recherche- und sieben KI-Ansichten, bestehende Kontrastfarben und fett gesetzte Titel. Keine zusätzlichen Abhängigkeiten. Keine Live-Registerabfragen oder Modellinferenz.

## Qualitätssicherung und offene Abnahme
- 158 Offline-Tests bestanden; ein Streamlit-Modul mit sieben Fällen übersprungen, weil Streamlit in der Testumgebung fehlt. Gegenüber v0.9.9 entfällt ein obsoleter Hilfetext-Testfall; vier neue Fälle für Chips, Auswahlzustand, amtliche IDs und unveränderte Zählung. Bestehende Navigations- und Stiltests an neue Oberfläche angepasst.
- Keine reale Browseraufnahme; CSS-Regeln sind keine Garantie für korrektes Layout in jeder Streamlit-Version. Windows, tatsächliche Darstellung (auch schmale Fenster, Zoom, Tastaturfokus), Fussleistenposition und die Chips sind praktisch zu prüfen. KI-Abnahme aus v0.9.9 weiterhin offen.
- Abnahme ohne neue Registerabfragen: bestehende Recherchen öffnen, zur KI und Verwaltung wechseln, zurück zu Recherche. Gemeinden wählen, alle Chips abwählen, Einzelne wählen, wieder alle wählen, zurück und vor; keine Trefferzählung auslösen. Alte Bewertungen anzeigen und Excel exportieren. Einstellungen speichern und neu starten. Bei leeren Profilen/Recherchen müssen die situativen Hinweise sichtbar bleiben.
