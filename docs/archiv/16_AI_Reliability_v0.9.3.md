# v0.9.3 – AI Reliability (RC)

## Anlass und Umfang
Die freigegebene Überarbeitung reagiert auf den Export mit acht Organisationen: zwei korrekte Ausschlüsse, sechs fehlgeschlagene KI-Bewertungen, keine gültige Punktebewertung. Die genaue Ursache der sechs damaligen Fehler ist nicht rekonstruierbar, weil die konkrete Validierungsursache nicht gespeichert wurde. Die aktuelle Änderung betrifft KI, Bewertungsregelwerk, technische Excel-Diagnose und Dokumentation. UI-Layout, Registerschnittstellen, sechs sichtbare Excel-Spalten, lokale Pfade, Modell und Gewichte bleiben unverändert. Keine zusätzlichen Registerabfragen, keine neuen Abhängigkeiten.

## Regelversion fundraising-contact-v3-experimental
- Vereinfachtes JSON-Schema: `theme`, `support`, `audience` mit `level`. Nur positive Kriterien erfordern zwei wörtliche Belege von 4–400 Zeichen. Unklare und negative Einschätzungen ohne positive Evidenz werden konservativ als `unklar` gespeichert; keine erzwungenen Zitate. Zusätzliche Felder (auch ein Modellscore) werden ignoriert und nie für die Punktberechnung verwendet.
- Jedes Kriterium wird unabhängig geprüft. Ein einziger Korrekturaufruf fordert nur noch fehlerhafte oder fehlende Kriterien an und enthält die konkrete, von Fundspace erzeugte Fehlerbeschreibung. Bereits akzeptierte Kriterien können dabei nicht überschrieben werden. Nicht auflösbare Kriterien bleiben unbekannt, ohne deren Gewichte auf andere Kriterien umzuverteilen. Teilbewertungen mit verbleibenden Fehlern werden im Grund ausdrücklich gekennzeichnet. Gibt es keinen einzigen validierbaren Kriterienwert, bleibt der Eintrag unbewertet; der Lauf verarbeitet die nächste Organisation. System- und Speicherfehler stoppen weiterhin den Lauf.
- Keine pauschalen Förderannahmen durch gemeinsame Wörter: fachgebundene Blockchain-/medizinische Belege werden im Satzkontext mit dem Profil abgeglichen. Gemeinnützigkeitsformulierungen wie «ohne wirtschaftliche/kaufmännische Tätigkeit» negieren nicht automatisch einen separat genannten Förderzweck. Die Heuristiken sind begrenzt und weder vollständige Branchenklassifikation noch semantischer Beweis.
- Explizite Unterstützung von Initiativen/Projekten mit Themenbezug zählt höchstens als teilweise Förderpassung, sofern keine konkretere finanzielle Unterstützung belegt ist. Plausible Unternehmenspassung benötigt einen konkreten, in beiden Quellen erkennbaren Geldgebertyp (aktuell eingeschränkter Wortschatz). Ein blosses Kulturthema oder der Standort begründet keine Förderung. Keine bestätigte Förderbereitschaft ableiten. Gewichte wie v0.9.2 (30/30/25/15), Ausschlussprüfung unverändert, Score weiterhin experimentell.
- Kürzere standardisierte Gründe zeigen positive Kriterien und gegebenenfalls den Hinweis auf offene Kriterien. Im ausgeblendeten Blatt `Bewertungen` gibt es neu `KI-Diagnose` (Erstversuch, verbleibende Fehler bzw. konkrete Fehlerursachen auch ohne frühere Bewertung). Keine Roh-Modellantworten, Zugangsdaten oder zusätzlichen Profildaten in Fehlerlogs speichern. Alte Regelversionen sind veraltet. Neubewertung mit «Alle Organisationen» berücksichtigt auch bisher fehlgeschlagene Einträge und Teilbewertungen; Historie bleibt erhalten.

## Referenzprüfung mit acht vorhandenen Organisationen
Die Original-Excel-Datei und das lokale Zauberlaternen-PDF wurden einmalig offline mit handformulierten, simulierten Modellantworten geprüft. Die Originaldateien werden nicht in Git oder im Release gespeichert. Dauerhafte Tests verwenden abstrahierte Fälle. Die folgenden Ergebnisse sind **keine tatsächlichen Qwen3-Bewertungen**:

| Referenzfall | Erwartetes und im Offline-Test erreichtes Resultat |
|---|---|
| Kultur- und Bildungsinitiativen | 45/100: direkte Themenpassung, teilweise Förderpassung; externe Gesuchsberechtigung offen |
| Kulturelle Veranstaltungen / Integration | 30/100: Themenpassung; Finanzierung nicht belegt |
| Sportwetten | Nicht geeignet, ohne Modellaufruf |
| Casino | Nicht geeignet, ohne Modellaufruf |
| Medizinischer Transport | Weitere Recherche erforderlich, kein Score |
| Myelomforschung | Weitere Recherche erforderlich, kein Score |
| Blockchain-Ausbildung | Weitere Recherche erforderlich, kein Score |
| Smarte Regionalprojekte | Weitere Recherche erforderlich, kein Score |

Die Zahlen illustrieren die Regelberechnung und sind keine verbindlichen fachlichen Soll-Scores. Eine bewusst irreführende Modellantwort kann trotz Belegprüfung weiterhin zu einer falschen Einstufung führen. Der Ausschluss für Glücksspiel ist nur bei aktiver Profilregel wirksam. Unbekannt bedeutet nicht ungeeignet.

## Abnahme
110 automatisierte Tests bestanden, ein Streamlit-Testmodul übersprungen. Zwölf neue Tests (inkl. acht abstrahierte Referenzfälle), alte Tests an den genehmigten teilweisen Erhalt gültiger Kriterien angepasst. Die acht tatsächlichen Datensätze separat offline geprüft. Ollama ist hier nicht verfügbar; die reale Modellqualität und Windows-/Browserintegration bleiben offen. Keine Register-Live-Tests. Nach Installation die gespeicherte Recherche öffnen, bestehendes Profil wählen, alle Organisationen neu bewerten und Excel neu erstellen. Keine erneute Registerrecherche und kein weiterer Modelldownload erforderlich, wenn Qwen3 8B bereits installiert ist.
