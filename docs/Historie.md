# Fundspace – wichtige Änderungen

| Stand | Was sich für Nutzer geändert hat |
|---|---|
| Aktuelle Oberfläche | Fundspace startet unter Windows mit React und lokalem FastAPI-Server. Einstieg ist «Meine Recherchen». Praktische Abnahme der Oberfläche und Migration am 14. Dezember 2026 bestätigt; der Streamlit-Rückweg wurde anschliessend entfernt. |
| KI-Bewertungen | Recherche, Profil, Umfang und Ergebnisse stehen auf einer Seite. Zusätzlich zu Ollama ist OpenAI optional verfügbar. Vor dem Start wird auf die Datenübermittlung und mögliche Kosten hingewiesen. |
| 0.9.22-rc.2 | Drei Kategorien ersetzen die frühere Einteilung. Bei offenen Fragen enthält die Bewertung einen konkreten Prüfschritt. Frühere Bewertungen bleiben erhalten. |
| 0.9.17 | SQLite speichert Recherchen, Fortschritt und Bewertungen. Der erste Start sichert und prüft vorhandene Altdaten vor der Umstellung. |
| 0.7.3 | Die Anwendung erhielt den Namen Fundspace. Der interne Datenordner und die Kennung für gespeicherte Zugänge blieben kompatibel. |

[Handbuch](README.md) · [Änderungsverlauf](../CHANGELOG.md)

Die früheren Konzepte, Entwürfe und Prüfberichte liegen im lokalen Git-Verlauf. Mit `git ls-tree -r --name-only b8ea804 docs` findest du die Dateinamen. Mit `git show b8ea804:docs/44_UX_Redesign_Frontend_Migration.md` kannst du beispielsweise das Arbeitspaket zur Umstellung lesen.
