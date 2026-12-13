# Fundspace v0.9.12 – Local Model Selection (RC)

## Freigegebener Umfang
Einstellungen → Lokale KI: Modellliste beim ersten Öffnen und bei erneutem Eintritt in die Einstellungen, manuelles Aktualisieren, Auswahl per Radio und ausdrückliches Speichern. Aktives Modell anzeigen; fehlende oder veränderte Modelle melden. Der Modellname steht in der Bestätigung der KI-Bewertung. Keine Änderungen an der qualitativen Regelversion, der Navigation, dem Registerabruf, den sechs Excel-Nutzspalten oder bestehenden Speicherpfaden.

## Lokale Modellidentität und Sicherheit
- Ollama: `GET /api/tags`, danach `POST /api/show` mit Modellname ohne Vereins-/Organisationsdaten. Nur lokal gemeldete Modelle mit positiver Dateigrösse, Digest, bestätigter `completion`-Fähigkeit und ohne erkennbare Cloud-Metadaten bzw. Cloud-Namenssuffix. Unbekannte Fähigkeiten werden nicht angeboten. Keine automatischen Downloads, Löschungen, Cloud-Fallbacks oder externen API-Aufrufe durch Fundspace. HTTP nur auf 127.0.0.1:11434, ohne Proxy und Redirects. Nicht als Nachweis einer netzwerkisolierten oder unveränderten Ollama-Installation verstehen; für eine zusätzliche systemweite Absicherung kann Ollamas Cloud-Funktion separat deaktiviert werden (keine ungefragte Änderung an Ollama).
- `ai-model.json` im bestehenden lokalen Datenordner, unabhängig von Zefix-Einstellungen. Ohne diese Datei bleibt `qwen3:8b` aus Kompatibilitätsgründen vorausgewählt (noch nicht auf einen Digest festgelegt). Explizites Speichern bindet Modellname und Digest. Vor jedem neuen Bewertungslauf Verfügbarkeit und Fähigkeiten prüfen; ein nach dem Speichern geänderter Digest erfordert erneute Bestätigung. Keine automatische Alternative.
- Modellwechsel während eines KI-Laufs in demselben Prozess gesperrt. Der Lauf ist an die ausgewählte Modellidentität gebunden; die Bestätigung muss bei einer Änderung wiederholt werden. Keine automatische Neubewertung. Eine parallele separate Fundspace-Instanz oder externe Änderung des Ollama-Modells während des Laufs ist nicht Teil des unterstützten Einzelinstanzbetriebs.
- Gültigkeit: Profil, Datenbasis, Regelversion, Modellname und (wenn gespeichert) Digest. Nicht passende Ergebnisse als veraltet anzeigen; früheres Ergebnis bis zur Neubewertung unverändert erhalten, danach in Historie verschieben. Frühere Einträge ohne Modellangabe werden dem früher fest vorgegebenen Qwen3 8B zugeordnet. Bei Rückkehr zu einer identischen Modellidentität können noch passende, nicht ersetzte Bewertungen wieder aktuell sein. Fehlerstatus ebenfalls modellbezogen. Export-Cache enthält die Modellidentität.
- Modellverfügbarkeit und Completion-Fähigkeit garantieren weder JSON-Konformität, Kontextkapazität, ausreichende Hardware noch fachliche Qualität. Bei Modellproblemen greifen die bestehenden Fehlerregeln. Modelle müssen vom Benutzer selbst in Ollama installiert werden.

## Quellen (öffentliche Dokumentation, keine Registeranfragen)
https://docs.ollama.com/api/tags
https://docs.ollama.com/faq

## Prüfbericht
`python -m pytest -q -rs`: 168 bestanden, 1 Streamlit-Modul (8 Fälle) übersprungen, da Streamlit nicht installiert ist. 7 zusätzliche Offline-Testfälle: Filterung und keine Inferenz bei Erkennung, unbekannte Fähigkeiten, persistente Auswahl und Nutzung im Batch, fehlendes/geändertes Modell ohne Fallback, Historie/Fehler/Export-Cache, Sperre während Lauf, beschädigte Auswahl/nicht erreichbares Ollama. Bestehende Versions- und Modellprüfungen angepasst; Streamlit-Tests an die explizite Rechtsformwahl und gemockte Modellliste angepasst; ein zusätzlicher Streamlit-Test für die Modellauswahl (nicht ausgeführt). Keine echten HTTP-Register- oder Ollama-Aufrufe; Browser-/Windows-/Modellqualität bleiben offen.

## Praktische Abnahme
Mit bestehender Recherche und Profil: Einstellungen öffnen, tatsächlich installierte lokale Modelle prüfen, eines speichern und nach Neustart kontrollieren. Bei Modellwechsel alte Bewertungen und Export auf «Bewertung veraltet» prüfen. Neue Bewertung nur bewusst starten; kurze Begründungen und Export kontrollieren. Ohne zweites Modell kann die Wechselprüfung nicht durchgeführt werden. Keine Registerabfrage erforderlich.
