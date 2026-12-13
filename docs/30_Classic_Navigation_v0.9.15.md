# Fundspace v0.9.15 – Classic Navigation

## Freigegebener Umfang

Variante A gemäss bestätigtem Bildentwurf: Wortmarke fundspace. ohne «Intelligente Geldgebersuche», Recherche / KI-Bewertungen / Vereinsprofile / Einstellungen unmittelbar nebeneinander als klassische Laschen. Aktive Hauptlasche hellblau mit 4 px blauer Unterstreichung; inaktive Laschen weiss auf Navy. Recherche-Unterlaschen auf heller Fläche, aktive Unterlasche hellblau gefüllt. Keine neue Funktion.

## Umsetzung

- Native Streamlit-Schaltflächen und bestehende Schlüssel beibehalten. Proportionale Spalten und expandierenden Abstand entfernen; CSS-Flex-Zeile mit inhaltsabhängiger Breite, 16 CSS-px Abstand und 12 px horizontaler Button-Innenpolsterung. Der tatsächliche sichtbare Textabstand enthält diese Innenpolsterung. Bei schmaler Breite darf die Zeile umbrechen.
- Header weiterhin mindestens 104 px hoch, Footer weiterhin mindestens 80 px. Logo-Trennlinie bei kleinen Fenstern ausgeblendet. Fokusrahmen beibehalten.
- Keine Änderung an Recherche, Schnittstellenschutz, Bewertung, Modellen, Speicherformat oder Export. Die zuletzt verwendete Recherche-Unterlasche wird weiterhin wiederhergestellt.
- Die ausdrücklich verlangte Freigaberegel ist in AGENTS.md präzisiert.

## Prüfungen

Ausgangsstand v0.9.14 (6e1e4f8): 183 Offline-Tests bestanden. Neuer Stand: 185 Offline-Tests bestanden, ein Modul mit acht Streamlit-Integrationstests übersprungen (Streamlit nicht installiert). Neue Tests prüfen CSS-Vertrag, Farbkontraste, native Navigation, aktive Laschen und Rückkehr zur zuletzt verwendeten Recherche. HTTP-Übertragungen über requests sind im Testlauf blockiert. Keine echten Registerabfragen oder KI-Inferenz.

Die Tests ersetzen keine Browserprüfung. Abnahme: alle vier Hauptlaschen anklicken, aktive Unterstreichung kontrollieren, Rückkehr zu Meine Recherchen prüfen, bei verschiedenen Fensterbreiten und Zoomstufen Lesbarkeit/Umbruch/Fokus kontrollieren. Windows und Browser bleiben offen. Keine weiteren Änderungen ohne ausdrückliche Zustimmung.
