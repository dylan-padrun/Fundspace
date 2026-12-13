# Fundspace – Dokumentation

[Installation und Bedienung](../README.md) · [Projektregeln](../AGENTS.md) · [Änderungsverlauf](../CHANGELOG.md)

Fundspace startet unter Windows mit React und FastAPI. Der Nutzer hat den Start bestätigt. Die vollständige Abnahme steht aus. Streamlit bleibt bis dahin als Rückweg erhalten.

## Woran arbeiten wir?

[Arbeitspaket 44](44_UX_Redesign_Frontend_Migration.md) beschreibt den Wechsel der Oberfläche. Im [Designvergleich](frontend/44B_Designvergleich.md) wurde Variante B für den Einstieg und A für neue Recherchen gewählt. Der [Umsetzungsbericht](frontend/44D_Beginn_Frontend_Migration.md) fasst die technischen Prüfungen zusammen.

Offen sind die vollständigen Abläufe für Recherche, Bewertung und Excel-Export, die Browserbedienung mit Tastatur und Zoom sowie Credential Manager, Update und Rückkehr mit einer gesicherten Datenkopie. Die [Roadmap](28_Produktivabnahme_Roadmap.md) dokumentiert die übergeordneten Abnahmekriterien.

## Wo finde ich die Vorgaben?

| Thema | Einstieg |
|---|---|
| Umfang und Prozesse | [MVP-Anforderungen](04_MVP_Requirements.md) und [Prozessablauf](03_Process_Design.md) |
| Oberfläche | [Designsystem](08_UI_UX_Design_System.md), [Interaktion](09_UI_Design_Patterns.md), [Usability](10_Usability_Checklist.md) und [bisherige Navigationsregeln](oberflaeche/) |
| Register | [Datenquellen](register/12_Register_Research_v0.8.0.md), [Schnittstellenschutz](register/22_Schnittstellenschutz_v0.9.8.md) und [Abrufgeschwindigkeit](register/29_Request_Workflow_v0.9.14.md) |
| Lokale Daten | [SQLite-Migration und Rückkehr](daten-und-sicherheit/32_Data_Migration_v0.9.17.md), [Datenbankkorrekturen](daten-und-sicherheit/36_Database_Corrections_v0.9.20-rc.2.md) und [Sicherheitskorrekturen](daten-und-sicherheit/38_Security_Corrections_v0.9.21-rc.2.md) |
| KI-Bewertung | [Drei Kategorien](41_AI_Assessment_Optimisation_v0.9.22-rc.2.md), [Referenzfälle](42_Reference_Catalogue_v0.9.22-rc.2.md), [Ollama](26_Local_Model_Selection_v0.9.12.md) und [optionale OpenAI API](43_OpenAI_API.md) |
| Versionierung | [Git-Workflow und Freigaben](11_Git_Workflow.md) |

## Frühere Entscheidungen einordnen

Die Dokumente 01–07 beschreiben die ursprüngliche Planung. Bei abweichenden Angaben gelten die später freigegebenen Entscheidungen in den Projektregeln und den jeweiligen Arbeitspaketen. Beispielsweise speichert Fundspace den Arbeitsstand in SQLite. Vor einer OpenAI-Bewertung erscheint ein Hinweis zu sensiblen Daten. Der PDF-Text wird dabei nicht angezeigt.

Das [Archiv](archiv/) enthält frühere Bewertungsverfahren, Nutzungsabläufe, Prüfberichte und die abgelöste Plattformfreigabe. Der [alte Referenzkatalog](21_Reference_Catalogue_v0.9.7.md) und seine [Auswertung](40_AI_Reference_Review_v0.9.22.md) bleiben für das KI-Prüfskript unter ihren bisherigen Pfaden verfügbar.
