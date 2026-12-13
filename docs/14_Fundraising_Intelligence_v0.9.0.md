# Fundspace v0.9.0 – Fundraising Intelligence (RC)

## Umfang und Grenzen
Ausgangspunkt v0.8.1 RC. Benutzer wünscht keine weitere UI-Umgestaltung und keine zusätzlichen Register-Live-Tests. Bestehende Profile, Ergebnisansicht, Datenpfade und Registerdienste bleiben erhalten. Funktionale Ergänzungen in den vorhandenen KI-Bereichen; kein neues Design. WP-06 gemäss MVP-Anforderungen, Datenmodell und Implementierungsplan. Keine endgültig kalibrierte Bewertungsskala.

## Bewertungsregelwerk (experimentell)
Bewertet wird ausschliesslich die mögliche Priorität einer Kontaktaufnahme, nicht eine Förderzusage, Förderwahrscheinlichkeit oder finanzielle Leistungsfähigkeit. Grundlagen: textlesbares Vereins-PDF, Organisationsname, Rechtsform, Sitz, Organisationszweck. Unternehmen: konkrete plausible Sponsoring-/Spendenpassung; fehlende Förderhistorie allein ist kein Ausschluss. Stiftungen/Vereine: Zweckpassung, Zielgruppe, Region; tatsächliche Gesuchsberechtigung separat prüfen. Vereinsseitige Ausschlüsse nur bei belegter Unvereinbarkeit. Keine fixen Kriteriengewichte, keine externe Recherche, keine erfundenen Fakten. Sitz allein genügt nicht. Vier bestehende Statuswerte bleiben bestehen:
- Nicht bewertet: kein Lauf für dieses Profil.
- Bewertet: experimenteller ganzzahliger Score 0–100, nur wenn Zweck und PDF mit wörtlichen Belegen vorhanden sind.
- Weitere Recherche erforderlich: unzureichende bzw. nicht abgesicherte Daten, kein Score.
- Nicht geeignet: nach Modellurteil belegter Ausschluss, kein Score.

Ein Schema erzwingt die erwarteten Felder, lokale Validierung prüft Datentypen, Werte und wörtliche Zitate (normalisierte Leerzeichen). Ungültige Struktur unterbricht den Lauf; fehlende oder nicht auffindbare Belege führen zu weiterer Recherche ohne Score. Die Prüfung belegt nur die Existenz der Zitate, nicht deren semantische Eignung oder die Wahrheit jeder Schlussfolgerung. Auch passende Zitate können zu falschen Schlussfolgerungen führen. Die Einordnung in 0–100 bleibt vorläufig und nicht empirisch kalibriert; menschliche Prüfung vor Kontaktaufnahme. Ältere Ergebnisse stammen ggf. aus der bisherigen schwächeren Validierung.

## Lokales Modell
Fest vorgesehener Testkandidat Qwen3 8B (`qwen3:8b`). Manueller Modellcheck über `GET /api/tags`, lokale strukturierte Generierung über `POST /api/generate`, beide auf `127.0.0.1:11434`. Keine System-Proxys oder Redirects, keine automatischen Modell-Downloads, kein Cloud-Fallback. Nur erwarteter Modellname mit Digest und positivem lokal gemeldetem Speicherumfang; gemeldete Remote-Modelle werden abgelehnt. Eine manipulierte bzw. extern weiterleitende lokale Ollama-Installation kann Fundspace nicht selbst kontrollieren. Für strikte Offline-Nutzung Ollama entsprechend lokal konfigurieren. Regelversion, Modell-Digest aus der Modellliste, Zeitpunkt, PDF-Hash und Datenhash werden gespeichert. Digest wird einmal zu Beginn des Laufs ermittelt; kein Wechsel des Modells während des Laufs. Kontext 8192, vorsorgliches Limit von 16000 Zeichen des serialisierten Eingabetexts; längere Eingaben werden zurückgewiesen statt abgeschnitten. Das Zeichenlimit ist kein garantierter Tokenlängennachweis. Kein Modell installiert oder gestartet in dieser Umgebung.

API-Dokumentation: https://docs.ollama.com/api/generate und https://docs.ollama.com/api/tags (abgerufen am 28.11.2026).

## Datenhaltung und Bedienung
Profil-PDF lokal; leere/geschützte PDFs abweisen. Bewertungen bleiben getrennt pro Organisation und Profil; bei Neubewertung wird der bisherige Stand in assessment_history bewahrt. Veraltete Ergebnisse bleiben erkennbar und können gezielt erneut bewertet werden. Auswahl: nur unbewertete, alle oder nur veraltete. Jede erfolgreich validierte Antwort wird vor dem nächsten Eintrag gespeichert. Kein automatischer Start oder Wiederholungsversuch; bei Unterbrechung kann die Auswahl unbewerteter Einträge erneut manuell gestartet werden. KI-Lauf weiterhin synchron, ohne eigene Pause; bestehender Import/Export bleibt unabhängig von Ollama nutzbar. Sechs Excel-Nutzspalten bleiben unverändert; Belege in Begründung, Metadaten im ausgeblendeten Blatt Bewertungen, nur gewähltes Profil. Ein alter Export enthält keine automatisch aktualisierten Bewertungen. Vor Versionswechsel Arbeitsordner sichern.

## Technische Prüfungen
75 Tests bestanden (18 neu), Streamlit-Modul mit fünf Fällen übersprungen (Streamlit nicht installiert); Syntaxprüfung und diff --check bestanden. Vorhandenes lokales Vereinsprofil mit pypdf gelesen (4863 Zeichen), sechs bereits vorhandene Live-Datensätze durch die Bewertungsfunktion mit simulierten Antworten verarbeitet. Keine Vereinsdateien, echten Registerdaten oder Modellantworten ins Repository übernommen. Keine zusätzlichen Live-Registerabfragen. Keine echte Modellinferenz.

## Offene Abnahme
Windows, Browser/Streamlit, Laufzeit und Speicher auf Zielhardware, tatsächliche Ollama-Kompatibilität, semantische Qualität, Konsistenz unterschiedlicher Rechtsformen, fachliche Score-Kalibrierung. Vor einer verbindlichen Bewertung kleines manuell geprüftes Referenzset mit vorhandenen Daten verwenden. Kein zusätzlicher Registerabruf nötig. Dieser RC ist keine vollständige fachliche oder produktive Freigabe.
