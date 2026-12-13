# 20 – Assessment Refinement (v0.9.7 RC)

## Ziel und Entscheidungsregeln
Fundspace ist eine offene Vorauswahl für mögliche finanzielle Unterstützung, keine Prognose von Förderzusagen. Die vier qualitativen Kategorien, drei technischen Status, lokale Inferenz und maximal zwei kurze Sätze ohne Beleglisten bleiben unverändert. Diese Konkretisierung ersetzt die Bewertungslogik in älteren Konzeptdokumenten, einschliesslich deren numerischer Vorschläge.

| Kategorie | Regel |
|---|---|
| Geeignet | Ein plausibler Förder-, Spenden- oder Sponsoringansatz rechtfertigt die weitere Verfolgung. |
| Weitere Abklärung erforderlich | Eine entscheidende Information fehlt oder ist mehrdeutig, nicht bloss eine unbekannte Förderhistorie. |
| Wenig geeignet | Ausreichend bekannte Tätigkeit, kaum plausibler Ansatz für finanzielle Unterstützung, kein eindeutiger Ausschluss. |
| Nicht geeignet | Konkrete Zweckbindung, fachliche Unvereinbarkeit oder Widerspruch zu Ethikregeln des gewählten Profils. |

- Regionale Nähe ist bereits durch die Recherche berücksichtigt. Der Sitzort wird nicht an das Modell übermittelt und soll weder bewertet noch begründet werden. Ausdrücklich dokumentierte geografische Förderbeschränkungen im Zweck bleiben relevant, sofern sie den Vereinsauftrag betreffen. Standort bleibt in den Registerdaten, Exporten und dem bestehenden Grundlagenhash erhalten.
- Den ganzen Zweck einschliesslich alternativer Förderzwecke, Einschränkungen und Verneinungen beurteilen. Keine Schlussfolgerung allein aus Name oder Rechtsform. Keine automatische Ablehnung aufgrund fehlender thematischer Ähnlichkeit.
- Operative Unternehmen: plausible Sponsoring- oder Spendenansätze, z. B. Kundschaft oder gesellschaftliche Sichtbarkeit, ohne bestätigte Förderhistorie oder zwingenden Themen-/Zielgruppenbezug. Keine erfundene tatsächliche Förderbereitschaft, Budgets oder Engagements.
- Zweckgebundene Organisationen: Förderauftrag und Begünstigte prüfen. Eindeutige unvereinbare Zweckbindung (z. B. ausschliessliche berufliche Vorsorge) ist ein Ausschluss; ein weiterer kompatibler Zweck kann die Einschätzung ändern. Nicht bloss Kooperation, sondern finanzielle Unterstützung beurteilen. Keine pauschalen Branchenlisten.
- Profilbezogene lokale Ausschlusslogik unverändert; keine neuen deterministischen Stiftungs- oder Branchenausschlüsse. Die differenzierte Zweckprüfung ist eine Anweisung an das Modell, keine rechtsverbindliche Prüfung. Mehrdeutige Ethik-/Präventionsfälle bleiben Abklärungsfälle.

## Umsetzung
`fundraising-qualitative-v2` ersetzt v1. Neue Regelversion markiert frühere Bewertungen als veraltet, ohne bestehende Daten zu löschen; erneute Bewertung nur nach explizitem Start. Die alte Einschätzung bleibt in der Historie nach Neubewertung erhalten. Änderungen beschränken sich auf Systemprompt, erlaubte Modell-Eingabefelder, Regel- und Softwareversion, Tests und Dokumentation. Modell, Schema, Validierung (320 Zeichen, höchstens zwei Sätze), UI, sechs Excel-Spalten, Speicherformat, LINDAS und Zefix unverändert. Die bisherigen Tests der Eingabefelder wurden an die bewusst entfernte Ortsangabe angepasst.

## Tests und Grenzen
Ausgangsstand 120 Offline-Tests bestanden. Neuer Stand 123 bestanden, ein Streamlit-Modul mangels Streamlit übersprungen. Drei zusätzliche Tests: gleiche Modell-Eingabe bei unterschiedlichem Sitz, vollständige Zweck-/Profilübergabe, Veralten und Historisierung v1. Die Tests verwenden simulierte Modellantworten; sie bestätigen weder fachliche Modellqualität noch zuverlässiges Befolgen aller Promptregeln. Der neue Katalog (docs/21_Reference_Catalogue_v0.9.7.md) enthält 80 synthetische Sollfälle als Entwurf; keine tatsächlichen Qwen3-Ergebnisse. Keine Registerabfragen, keine Ollama-Inferenz, keine Installation, keine neue Windows-/Browserabnahme.

## Abnahme
Bestehende Recherche mit aktuellem Profil öffnen und alle Organisationen erneut bewerten. Export prüfen: keine regionale Nähe als Begründung, vollständige Betrachtung mehrteiliger Förderzwecke, eindeutige Zweckbindungen, keine unnötigen Abklärungsfälle allein wegen unbekannter Förderhistorie. Der Katalog ist für spätere lokale fachliche Qualitätssicherung vorgesehen, nicht für automatische Abfragen. Die Schnittstellenschutz-Funktion bleibt das separat freigegebene Paket v0.9.8.
