# Fundspace v0.9.14 – Recherchebezogene Abrufgeschwindigkeit

## Freigabeumfang
- Schritt 3: Modus vor dem manuellen Zählen festlegen, Standard 5 s, Schonend 10 s (Vorschlag), besonders schonend 30 s, individuell 5–120 s.
- Schritt 5: kompakte Zusammenfassung mit Geschwindigkeit; `request_config` in `parameters.json`, bei manueller Wiederaufnahme erneut verwendet. Alte Aufträge und Katalogpflege nutzen 10 s. Alte globale Einstellungen werden nicht gelöscht, aber ignoriert.
- Einstellungs-Karte Schnittstellenschutz und Buttons Wartezeit aktualisieren entfernt. KI-Radio ohne leeren Platzhalter, bei fehlendem bisherigem Modell keine Vorauswahl.

## Schutzlogik
Die alte Mindest-Sperrfrist von 60 Sekunden bei HTTP 429/503 ohne Retry-After entfällt. Nach ausgeschöpften transienten Wiederholungsversuchen entfällt ebenfalls die zusätzliche Sperrfrist. Startbuttons bleiben benutzbar, sofern kein Auftrag läuft. Ein Auftrag wird weiterhin ausschliesslich bewusst gestartet oder fortgesetzt. Die zentrale HTTP-Schicht hält die gewählten Abstände und Serialisierung sowie explizites Retry-After ein. Eine 429/503-Antwort führt zum Pausieren; ohne Retry-After darf manuell erneut versucht werden, unter Beachtung des regulären Abstands. Bestehende aktive alte Fristen bleiben bis zum Ablauf erhalten: ihre Herkunft wurde nicht separat gespeichert. Absturzreservierung und Schutz vor beschädigtem Zustand bleiben erhalten. Kein automatischer Countdown vor Start.

## Prüfung
183 bestandene Offline-Tests, ein übersprungenes Streamlit-Modul (8 Tests). Simulierte HTTP-Antworten prüfen fehlende und kurze/lange Retry-After-Werte, scoped Konfiguration und UI-Startverhalten. Keine tatsächlichen Registerabfragen oder KI-Inferenz. Windows-Installation und tatsächliche Darstellung weiterhin offen. Vor Update den lokalen Datenordner sichern.
