# Benutzerabnahme pro Veröffentlichung

- [ ] Wizard ohne Anleitung durchlaufen.
- [ ] Alle erreichten Schritte und Zurück testen; Eingaben bleiben erhalten.
- [ ] Suchgebiet ändern: Trefferzahl erneut erforderlich.
- [ ] Rechtsform ändern: Trefferzahl erneut erforderlich.
- [ ] Alle / benutzerdefinierte Anzahl und Grenzwerte prüfen.
- [ ] Keine Detailabfrage vor ausdrücklichem Start.
- [ ] Navigation während und nach Download; Pause, Fortsetzung und Excel prüfen.
- [ ] Verständliche leere Zustände und Fehlermeldungen.
- [ ] Tastatur, Fokus, Kontrast, Zoom und Fenstergrössen prüfen.
- [ ] Windows-Zugang und vorhandene Recherchen bleiben erhalten.

Stand 0.5: Browser- und Windows-Abnahme ausstehend. Sechs bestehende automatisierte Fachtests bestanden; keine UI-Tests ausgeführt.

Stand 0.7.0: 14 Fach-/Hilfsfunktionstests bestanden; zwei AppTest-Fälle vorhanden, nicht ausgeführt (Streamlit fehlt). Browser, Windows und WCAG-Abnahme offen. Excel-Erzeugung nur auf Anforderung und ausgeblendete technische Blätter zusätzlich prüfen.

## Zusätzliche Abnahmekriterien v0.7.1
- [ ] Stepper, Abstände, Gruppierung und Navigation im realen Browser bei schmaler und breiter Darstellung prüfen.
- [ ] Tastaturbedienung, Fokus, Kontrast und Statusbeschriftung prüfen.
- [ ] Ohne Trefferabfrage kein Downloadumfang und kein Weiter; bei geänderten Kriterien alte Trefferzahl verwerfen.
- [ ] LINDAS/Zefix, Trefferzahl, Limit, lokale Speicherung und optionale KI sind vor der jeweiligen Aktion verständlich.
- [ ] Null Treffer und Abfragefehler erklären; keine vertraulichen technischen Details anzeigen.

## Ab v0.7.2
- [ ] Kopfzeilen und Hilfe auf allen Hauptseiten visuell konsistent; keine dekorativen Zusatzfarben.
- [ ] Farbkontrast mindestens 4.5:1 für normale Texte; Status nicht allein über Farbe.
- [ ] Aktiver Bereich wechselt nach positiver Trefferzahl; Nulltreffer und Fehler lassen Umfang gesperrt.
- [ ] Browser, Tastaturfokus und native Widgets praktisch prüfen.

## Ab v0.7.5
- [ ] Alle vier Hauptseiten haben Navy-Arbeitsfläche mit weissen Inhaltskarten; keine unlesbaren Texte auf dunklen Flächen.
- [ ] Kartenkopfzeilen sind bündig, Felder und Hinweise klar gruppiert; Abstände entsprechen dem Design bei Desktopbreite und schmalen Fenstern.
- [ ] Stepper, bereits erreichte Schritte, Zurück/Weiter und Start-Button per Maus und Tastatur prüfen; Weiter rechtsbündig und gesperrte Aktionen deutlich erkennbar.
- [ ] Native Eingabefelder, Fehlermeldungen, Dialoge, Tabellen und Dateiupload bei Zoom und schmaler Ansicht visuell prüfen.
- [ ] Nach Trefferabfrage und bei null Treffern: Zustand und Hilfe bleiben lesbar; gespeicherte Eingaben bleiben erhalten.

## Ab v0.7.6
- [ ] Full Navy über die gesamte sichtbare App, auch bei leerem Inhalt und Scrollen; keine hellgraue Aussenfläche, weisse Inhaltskarten bleiben lesbar.
- [ ] Sidebar: Logo, Recherche/Verwaltung, linksbündige Labels und Icons, aktiver Menüpunkt, Hover, Tastaturfokus; Status/Version am unteren Rand und bei geringer Höhe erreichbar. Zefix-Status als hinterlegt, nicht als live geprüft interpretierbar.
- [ ] Bei Full HD, QHD, 4K und 100 % Browserzoom wird die Breite sinnvoll genutzt; Ergebnisliste breit. Bei schmalem Arbeitsbereich (bis 860 px) und 200 % Zoom stapeln die Gruppen ohne horizontalen Überlauf. Keine unlesbaren Eingabefelder oder Popover.
- [ ] Gemeinden/Rechtsformen links, Hilfe rechts; Umfang nebeneinander bzw. untereinander. Alle Eingaben, Trefferzahl, Zustandswechsel, Zurück/Weiter und Bestätigung weiterhin korrekt. Kein Download allein durch Layout/Navigation.
- [ ] Alle vier Hauptseiten, Sidebar-Kollaps und die Fusszeile visuell prüfen. CSS- und Fachtests ersetzen keine Browserabnahme.

## Ab v0.7.7
- [ ] Bei 100 % Zoom: Sidebar-Labels und Icons gut lesbar; 280 px Sidebar, 48 px Ziele, 32 px Seitentitel und 16 px Fliesstext im Desktop-Viewport überprüfen.
- [ ] Wizard, Profile und Einstellungen bei Full HD/QHD/4K linksbündig und maximal 1440 CSS-px, Stepper maximal 880 CSS-px; Eingaben nicht unnötig breit. Ergebnistabellen nutzen die verfügbare Breite.
- [ ] Sidebar-Status und Version unten bei ausreichender Höhe; bei kurzen Fenstern und 200 % Zoom ohne Überdeckung oder abgeschnittene Inhalte erreichbar. Sichtbare Fokuszustände, Popover und Navigation praktisch prüfen.
- [ ] Gruppen stapeln auf schmalen Fenstern, Texte umbrechen sauber, Zurück/Weiter an Kartenrändern. Alle vier Hauptseiten und alle Wizard-Schritte praktisch prüfen. Keine Abnahme nur anhand von CSS-Tests.

## Ab v0.7.8
- [ ] Desktop: Stepper 56-px-Kreise, 20-px-Labels, 16-px-Status; aktuelle Position und Verbindungslinien sichtbar. Bei schmalem Arbeitsbereich und Zoom kein Überlauf.
- [ ] Sidebar: 12 px innerhalb, 32 px zwischen Navigationsgruppen; Status und Version unten bzw. bei kurzer Höhe durch Scrollen erreichbar.

## Ab v0.7.9
- [ ] Gemeinde- und Rechtsformauswahl mit Hilfe darunter bei allen Fensterbreiten.
- [ ] Umfang: Kriterien, LINDAS und nach positiver Trefferzahl Zefix untereinander; vor der Zählung keine Zefix-Karte oder Umfangsauswahl.
- [ ] Null Treffer, Abfragefehler, erneute Abfrage und geänderte Kriterien sperren die Bestätigung bis zu einer gültigen positiven Trefferzahl.
- [ ] Beide Umfangsoptionen, Rücknavigation und bewusster Downloadstart bleiben bedienbar.
- [ ] Browser- und Tastaturabnahme einschliesslich schmaler Fenster und grosser Bildschirme; Gestaltung mit freigegebener Vorschau vergleichen.

## Ab v0.8.1 (ersetzt abweichende ältere Gestaltungskriterien)
- [ ] Heller Arbeitsbereich, dunkle Sidebar, konsistente Karten und Kontrast auf allen Seiten prüfen.
- [ ] Sidebar bei hoher, normaler und niedriger Fensterhöhe: Marke oben, Gruppen grosszügig verteilt, Status/Version unten bzw. scrollbar.
- [ ] Auf Kreis und Schrittnamen klicken, per Tastatur fokussieren und auslösen. Kein separates Dropdown; nicht erreichte Schritte gesperrt.
- [ ] Zurückspringen und erneut vorwärts springen ohne Änderung: Eingaben und vorhandene Treffer behalten. Bei geänderten Kriterien spätere Schritte wieder sperren. Keine Netzabfrage durch Navigation.
- [ ] 100 % und erhöhter Browserzoom sowie schmale Fenster praktisch prüfen. Stand RC.1: 57 automatisierte Tests bestanden, fünf Streamlit-AppTest-Fälle nicht ausgeführt (Streamlit fehlt); Browser/Windows nicht geprüft.

## Ab v0.9.1 (ersetzt frühere Umfangs-/Vier-Schritte-Prüfungen)
- [ ] Alle fünf Schritte enthalten jeweils nur eine Hauptaufgabe und eine Inhaltskarte.
- [ ] Trefferzahl und Umfang nie auf derselben Seite; nur manuelle Zählung, danach Weiter.
- [ ] Umfang und Bestätigung bei null Treffern, Fehlern, erneuter Zählung oder geänderten Kriterien gesperrt.
- [ ] Erreichte Schritte direkt per Kreis/Label anwählbar; keine redundanten Ändern-Buttons. Keine API-Abfrage durch Navigation.
- [ ] Beide Umfangsoptionen, korrekte Trefferzahl in der Bestätigung und ausdrücklicher Start; fünf Kreise mit korrekter Verbindungslinie bei Desktop, schmaler Breite und Zoom.

## Ab v0.9.4
- [ ] Sidebar Analyse eindeutig sichtbar, bei geringer Höhe alle Menüpunkte und Status erreichbar.
- [ ] Meine Recherchen ohne KI-Steuerung; je Ergebnisbereich nur ein Excel-Downloadbutton. Profilbezug beim Export eindeutig.
- [ ] Vier Analyseschritte mit direkter Rücknavigation, ungültige Folgeschritte gesperrt. Keine KI-/Registerabfrage durch Navigation, Export oder Anzeige vorhandener Bewertungen.
- [ ] Laufende Bewertung zeigt Fortschritt; nach Erfolg/Teilfehler Statuszahlen und bewerteten Export prüfen. Fehlgeschlagene Bewertungen gezielt wiederholen.
- [ ] Tatsächliche Streamlit-/Windows-Darstellung und Download prüfen; Offline-Tests ersetzen dies nicht.

## Ergänzung v0.9.6 (massgebend)
- Alle fünf Hauptseiten: Titel und Kartentitel in 700, gemeinsame kontrastreiche Palette, sichtbarer Fokus und kontrastreiche Eingaberahmen.
- KI-Wizard: sieben getrennte Ansichten; Bestätigung, Fortschritt, Übersicht und Ergebnisliste niemals auf derselben Ansicht kombinieren. Vorhandene Bewertungen ohne erneuten Modellstart anzeigen.
- Excel nur auf der Ergebnisansicht, ein Downloadbutton. Keine zusätzlichen Registerabrufe.
- Browserprüfung: alle Seiten sowie sieben KI-Schritte bei normaler und schmaler Arbeitsfläche, Tastaturbedienung, Zoom, nicht abgeschnittene Metriklabels und lesbare Statusanzeigen prüfen. Noch offen.

## Gültige Navigation ab v0.9.10
Die obere Navigation ersetzt die Sidebar. Recherche-Laschen, Systemstatus in der Fussleiste, Rechtsformen als Chips und Textauswahl gemäss [v0.9.10](oberflaeche/24_Navigation_UI_Simplification_v0.9.10.md). Abweichende historische Layoutregeln sind ersetzt. Browser-/Windows-Abnahme bleibt erforderlich.

## Header ab v0.9.15
Massgebend ist der freigegebene [klassische Header](oberflaeche/30_Classic_Navigation_v0.9.15.md): Wortmarke ohne Untertitel, kompakte vier Hauptlaschen mit 16 px Abstand und blauer Unterstreichung der aktiven Lasche. Sekundäre Recherche-Laschen mit heller aktiver Fläche. Keine verteilten Navigationsgruppen. Tastaturfokus, Umbruch bei kleiner Fensterbreite und bestehende Arbeitszustände sind bei der Browserabnahme zu prüfen.
