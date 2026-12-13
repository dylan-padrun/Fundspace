# Optionale OpenAI API für KI-Bewertungen

Die freigegebene Erweiterung führt OpenAI neben Ollama ein. Fundspace verwendet zunächst den festen Modellstand GPT-5.4 mini vom 17. März 2026. Die fachliche Modellabnahme ist separat. Eine Modellliste wäre erst sinnvoll, wenn weitere Modelle mit dem Bewertungsschema geprüft sind.

- Das API-Projekt und die Abrechnung gehören dem Nutzer. Die Zugriffsprüfung liest die Modellmetadaten. Die Abrechenbarkeit wird dadurch nicht bestätigt.
- Für beide Anbieter gilt dasselbe Vereins-PDF. OpenAI erhält erst beim bewussten Start den ausgelesenen Text. Die Startansicht nennt die übertragenen Felder, mögliche Kosten und den Hinweis zu sensiblen Daten und Modelltraining. Die Ausführung prüft Auswahl, Rechercherevision, PDF-Version und Prüfsumme des Texts erneut.
- OpenAI erhält maximal eine Responses-Anfrage je Organisation und maximal zehn Anfragen je manuell bestätigtem Lauf. Die Anfrage setzt `store: false`. Die [OpenAI-Datenkontrollen](https://developers.openai.com/api/docs/guides/your-data) beschreiben die geltenden Aufbewahrungsregeln.
- Antworten verwenden das bestehende Bewertungsschema und den lokalen Validator. Einzelfehler werden gespeichert. Verbindungs-, Berechtigungs- und Kontingentfehler stoppen den Lauf. Frühere Ergebnisse bleiben erhalten.
- Die Einstellungen liegen in einer zusätzlichen lokalen SQLite-Tabelle, die beim ersten Speichern angelegt wird. Bestehende Bewertungsdaten und die Schema-Version bleiben erhalten. Historische Ergebnisse ohne Anbieterangabe werden als Ollama behandelt. Anbieter, Modell und Prüfsumme des verwendeten Profiltexts erscheinen im technischen Bewertungsblatt.

Gespeicherte Auszüge aus früheren Versionen bleiben in der lokalen Datenbank. Der neue Ablauf verwendet sie nicht. Frühere OpenAI-Bewertungen mit abweichender Text-Prüfsumme werden als veraltet angezeigt.

## Praktische Abnahme

- Ollama-Voreinstellung, Anbieterwechsel, Schlüssel speichern und entfernen sowie die getrennte Statusanzeige für den Modellzugriff am System-Schlüsselbund prüfen.
- Bestätigung ohne Textauszug, bei Profilwechsel und nach Änderungen in einem anderen Tab prüfen. Bei schmaler Ansicht und mit Tastatur muss die Vorschau vor dem Start erreichbar sein.
- Mit synthetischem Profil und synthetischen Organisationen eine ausdrückliche OpenAI-Bewertung prüfen. Separat Zugriff, Kostenanzeige und fachliche Antworten beurteilen.
- Export und Historie nach Anbieterwechsel prüfen. Browser-, Windows- und Live-Abnahme sind offen.
