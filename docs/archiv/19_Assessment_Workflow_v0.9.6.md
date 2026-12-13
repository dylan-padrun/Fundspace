# Fundspace v0.9.6 – Assessment Workflow Refinement

## Umfang
Freigegeben: sieben getrennte Ansichten für KI-Bewertungen und appweit bessere Kontraste sowie fette Titel. Das bisherige Design, die Navigation und der Recherchewizard bleiben grundsätzlich bestehen. Die Prompt-Optimierung folgt separat. Bewertungsregelversion `fundraising-qualitative-v1` bleibt gleich; aktuelle Bewertungen werden wegen dieses Updates nicht veraltet.

## Ablauf
1. Recherche auswählen.
2. Vereinsprofil auswählen.
3. Bewertungsumfang wählen.
4. Bestätigung: ausschliesslich nach bewusstem Start wird eine einmalige lokale Startfreigabe erzeugt. Alternativ vorhandene Bewertungen anzeigen.
5. Bewertung: eigene Fortschrittskarte mit Anzahl und nächster Organisation, lokale Speicherung unverändert. Nach Ende explizit weiter zur Übersicht. Modell- oder Systemfehler erscheinen hier. Wiederbesuch startet nicht erneut. Der synchrone Lauf besitzt wie zuvor keine Pause.
6. Übersicht: fachliche und technische Statuszahlen für alle gespeicherten Organisationen des gewählten Profils; keine Tabelle oder Export. Ohne neuen Lauf ist Schritt 5 sichtbar als übersprungen gekennzeichnet.
7. Ergebnisse: Tabelle, Suche und einzelner Excel-Download; keine Statistik-Karte. Export umfasst alle gespeicherten Organisationen des Profils, unabhängig vom Suchfilter.

Die lokale Sitzungsfreigabe ist an Recherche, Profilversion und Umfang gebunden. Auswahländerungen invalidieren spätere Schritte. Vor dem Start unter der bestehenden Schreibsperre Profilversion und gewählte Schlüssel erneut prüfen. Kein neuer Registerdienst-Aufruf. Ein unterbrochener Start wird nicht automatisch wiederholt. Die Bewertungshistorie und der Excel-Aufbau bleiben unverändert.

## Designregeln
- Appweite Seitentitel, Untertitel im Sinne von Überschriften, Kartentitel und Sidebar-Gruppentitel: Schriftgewicht 700. Logo 800 wie zuvor.
- Bestehende Palette: Navy #16243A auf Weiss #FFFFFF, Text #182230, Sekundärtext #475569, Sidebar-Text #CBD5E1, Primäraktion #2563EB mit Weiss. Hover #1D4ED8. Eingaberahmen #64748B. Fokus im Hauptbereich #2563EB, Sidebar #93C5FD.
- Geprüfte Textfarbpaare mindestens 4,5:1; geprüfte Eingaberahmen und Fokusfarben mindestens 3:1. Keine vollständige WCAG-Konformitätsprüfung.
- Sieben native Stepper-Schaltflächen, Nummern 1–7, Klartextstatus. Bei wenig Platz kann der Stepper horizontal scrollen (760 px Mindestbreite der Schrittleiste). Kein neues Fenster des Betriebssystems, sondern eigenständige Ansicht innerhalb derselben App.

## Prüfungen und Grenzen
120 Offline-Tests bestanden (zwei zusätzliche Tests sowie erweiterte vorhandene Tests). Simulierter UI-Durchlauf: Start erst in Schritt 5, getrennte Übersicht und Export, bestehende Bewertungen ohne Inferenz, Rücknavigation ohne Wiederholung, Profilwechsel, Modellfehler und gesperrte spätere Schritte. Farbkontraste mathematisch geprüft. Keine tatsächliche Modellinferenz und keine Registerabfrage. Streamlit fehlt; sechs AppTest-Fälle (ein Testmodul) wurden nicht ausgeführt. Keine echte Browseraufnahme oder Windows-Abnahme. Insbesondere Responsivität, Fokusverhalten, Status-/Metriklabel-Umbruch und das sichtbare Fortschrittsverhalten im Browser müssen praktisch geprüft werden.
