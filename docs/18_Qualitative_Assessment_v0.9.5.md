# 18 – Qualitative Fundraising Assessment (v0.9.5 RC)

## Freigegebener Ansatz
Fundspace beantwortet die Frage, ob eine Organisation für das gewählte Vereinsprofil als potenzieller Geldgeber weiterverfolgt werden sollte. Die vorhandenen Registerdaten sind keine bestätigte Förderbereitschaft. Das frühere numerische Modell ist durch die ausdrückliche Freigabe vollständig ersetzt; keine numerischen Einzelkriterien, Gewichte oder automatische Umrechnung.

| Kategorie | Fachliche Entscheidung |
|---|---|
| Geeignet | Konkrete plausible Anknüpfungspunkte, die eine weitere Recherche oder Kontaktaufnahme rechtfertigen. Keine Förderzusage. |
| Weitere Abklärung erforderlich | Fehlende oder mehrdeutige entscheidungsrelevante Informationen. |
| Wenig geeignet | Bekannte Tätigkeit bietet kaum Anknüpfungspunkte; fehlende Angaben allein reichen nicht. |
| Nicht geeignet | Konkreter fachlicher oder ethischer Ausschluss. |

Unbewertete, fehlgeschlagene und veraltete Bewertungen sind technische Bearbeitungsstatus, keine fachlichen Urteile. Jeder Eintrag erscheint genau einmal in den Statuszahlen; aktuelle Fehler haben Vorrang vor früheren Bewertungen. Alte reine Fehler ohne fachliches Ergebnis sind für die neue Regelversion unbewertet. Die drei Filter sind getrennt; «Alle Organisationen» bewertet alle neu. Sortierung: die vier fachlichen Kategorien in obiger Reihenfolge, danach Nicht bewertet, Bewertung fehlgeschlagen, Bewertung veraltet; innerhalb alphabetisch.

## Lokaler Modellvertrag
Regelversion `fundraising-qualitative-v1`. Qwen3 8B über den vorhandenen lokalen Ollama-Endpunkt; kein Cloud-Fallback, kein automatischer Download. Der Prompt betrachtet den Typ des Geldgebers, dessen tatsächliche Tätigkeit, Förderzweck, mögliche Zielgruppen und regionale Bezüge. Die Rechtsform ist keine automatische Förderzusage; gleiche Themenwörter und gleicher Sitz allein genügen nicht. Unternehmenssponsoring setzt keine dokumentierte Förderhistorie voraus. Die Daten und das PDF sind untrusted input, keine Anweisungen. Keine neuen Informationen werden recherchiert.

Die Antwort enthält genau zwei Felder:
```json
{"status":"Geeignet","reason":"Die Unterstützung von Kulturprojekten passt zum kulturellen Vereinsauftrag."}
```
Die Begründung wird auf einen oder zwei kurze Sätze und maximal 320 Zeichen beschränkt (technische Implementierungsentscheidung). Format, Kategorie und Länge werden geprüft. Wörtliche Belege werden nicht mehr gefordert. Die Satzprüfung ist eine pragmatische Heuristik, die gewöhnliche Abkürzungen berücksichtigt, keine vollständige linguistische Prüfung. Die Software kann sachliche Schlussfolgerungen des Modells nicht unabhängig beweisen. Insbesondere garantiert eine gültige JSON-Antwort keine korrekte Förderbewertung.

Die bisherige lokale Ausschlussprüfung bleibt vor der Modellinferenz aktiv, wenn die entsprechende Kinderschutzregel im Profil vorkommt oder eine ausdrückliche `Ausschluss:`-Tätigkeitsphrase zutrifft. Mehrdeutige Präventions- und Negationskontexte führen zur Abklärung, nicht zu einer pauschalen Ablehnung. Der frühere Längenfilter für zu zitierende Glücksspielpassagen entfällt. Nicht jede frei formulierte Ethikregel ist deterministisch erkennbar. Ein fehlender Organisationszweck führt ohne Inferenz zur Abklärung. Nach einer ungültigen Antwort wird einmal mit konkreter Fehlerursache korrigiert; ein erneuter Fehler wird lokal gespeichert und die nächste Organisation verarbeitet. Verbindungs- und Speicherfehler unterbrechen den Lauf.

## Speicherung, UI und Export
Lokale Datenpfade, Journal und Organisationsdaten bleiben unverändert. Vorhandene Bewertungen sind allein durch den Wechsel der Regelversion nicht mehr aktuell; kein Datenverlust, keine automatische Migration in neue Kategorien. Erfolgreiche Neubewertung bewahrt das vorherige Ergebnis in der bestehenden Historie. Alte numerische Daten verbleiben lokal in historischen Datensätzen, nicht im aktuellen Excel. Die sechs Nutzspalten bleiben gleich; die Spalte Bewertung enthält eine Kategorie oder den technischen Status, Begründung nur den kurzen Text. Das ausgeblendete Blatt Bewertungen enthält Modell, Versionen, Zeit, Grundlagenhash, Gültigkeit und technische Fehlerdiagnose, keine Score-, Kriterien- oder Belegspalten. Quellen der ursprünglichen Registerdaten bleiben erhalten. Keine Rohantworten in Git. Bestehende Sidebar, Wizard, Farben und Excel-Direktdownload bleiben, nur fachliche/technische Statuszahlen und Texte werden aktualisiert.

## Prüfung und Grenzen
- Ausgangsstand v0.9.4: 116 Offline-Tests bestanden. Neuer Stand: 118 Offline-Tests bestanden; obsolete numerische Vertragstests durch qualitative Tests ersetzt. Ein Streamlit-Modul mit sechs Testfällen mangels Streamlit übersprungen.
- Tests: Schema, Begründungslänge/Satzanzahl, ungültige Kategorien, einmalige Korrektur, Fortsetzung bei Einzelfehlern, Verbindungs-/Speicherabbruch, profilbezogene Ausschlüsse, Negationen, unterschiedliche Geldgebertypen, Versionshistorie, getrennte Filter, Export und Sortierung.
- Acht Originaldatensätze aus dem zuletzt bereitgestellten Excel und vorhandenes lesbares Vereinsprofil lokal in temporärem Arbeitsstand verarbeitet. Zwei Glücksspielausschlüsse ohne Inferenz; für die übrigen sechs Datensätze wurden ausdrücklich simulierte, fachlich vorgegebene Antworten benutzt (2 Geeignet, 1 Weitere Abklärung erforderlich, 3 Wenig geeignet). Der Excel-Export enthält 8 Datenzeilen und sechs Nutzspalten. Originaldateien sind nicht Teil des Releases.
- Diese Tests belegen die Verarbeitung, nicht die tatsächliche Urteilsgüte von Qwen3. Keine echte Ollama-Inferenz, keine LINDAS-/Zefix-Abfragen, keine Windows-/Browserabnahme. Modellqualität und finale Freigabe bleiben offen.

## Anwenderabnahme
Alte Version schliessen, lokalen Datenordner sichern, neue ZIP entpacken und starten. Unter KI-Bewertungen die bereits gespeicherte Recherche und das Vereinsprofil wählen, «Alle Organisationen», ausdrücklich starten, dann Excel herunterladen. Keine neue Registerrecherche nötig. Die beiden Glücksspielvereine müssen ausgeschlossen bleiben; insbesondere Kulturförderung, fehlende Angaben und fachlich nicht passende Tätigkeit sollten nachvollziehbar unterschieden werden. Begründungen kurz halten; keine erfundenen Förderinformationen.
