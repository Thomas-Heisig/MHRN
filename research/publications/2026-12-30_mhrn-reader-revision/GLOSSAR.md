# Glossar – Begriffe, Zustände und Instrumente

[Leseführung](README.md) · [Manuskript](MANUSCRIPT.md) · [Befundübersicht](BEFUNDE.md)

Dieses Glossar erklärt die Begriffe auf der Ebene des Forschungsprojekts, nicht als universelle Definitionen der Neurowissenschaft. Für Rechenregeln, Uhrmodelle, Formate und Grenzwerte gelten die jeweils verlinkten Quellenverträge.

## Modell und funktionale Prüfung

| Begriff | Bedeutung und Prüfgrenze |
| --- | --- |
| SNN / spikendes Netz | Dynamisches Netz mit expliziten Neuronenzuständen und diskreten Ereignissen (Spikes). Ein Spike ist hier ein simuliertes Ereignis; er ist keine Messung eines biologischen Neurons. |
| LIF / Izhikevich | Zwei unterschiedliche vereinfachte Rechenmodelle für neuronale Dynamik. Schwellen- und Resetverhalten, numerischer Übergang und Zeitschritt sind getrennt zu prüfen. [Modellbefund](../../registry/evidence/EVID-2026-18.json) |
| Rekurrenz | Rückkopplung durch gerichtete Verbindungen im Graphen. Rückkopplung kann Aktivität erhalten, verstärken oder stabilisieren, erzeugt aber nicht automatisch Gedächtnis. |
| Synapse / Plastizität | Verbindung mit explizitem Zustand, Gewicht und gegebenenfalls Verzögerung; Plastizität bedeutet eine definierte zustands- bzw. ereignisabhängige Änderung. Die tatsächliche Änderung, ihr Auslöser und ihr funktionaler Nutzen werden getrennt gemessen. |
| STDP und Eligibility | Zeitabhängige Plastizitätsregel bzw. zeitlich begrenzte Zustandsmarkierung, die eventuelle spätere Änderungen ermöglicht. Die Markierung ist noch keine Gewichtsänderung; ein Belohnungssignal ist kein Lernnachweis. [Architektur](../../../docs/02-architecture/ARCHITECTURE.md) |
| Homöostase | Regelung dynamischer Aktivität um definierte Arbeitsbereiche. Zielwerte, Integrationsfenster und Eingriff müssen dokumentiert sein. Stabile Aktivität ist nicht automatisch nützliche Funktion. |
| Strukturplastizität | Änderungen an Verbindungen bzw. am Netzgraphen, getrennt von Gewichtslernen. Antrag, Auswahl, tatsächlicher Eingriff und Zustandsfolge sind verschiedene Dinge. |
| Sparse Graph | Materialisiertes Netz, in dem nur ein Teil möglicher Verbindungen vorhanden ist. Koordinaten, Kantenliste, Verzögerungen und Ressourcenbudget müssen getrennt beschrieben werden. |
| 5D-Adressraum | Fünfkoordinatige Repräsentation des Netzes. Keine Behauptung realer fünf Raumdimensionen, kein erbrachter genereller Leistungsvorteil. |
| MSBA | Modalitätsspezifische synaptische Bahnarchitektur. Getrennte Bahnen bzw. funktional begrenzte Bereiche sollen unterschiedliche Modalitäten behandeln; die untersuchten Kosten-/Payloadvergleiche sind enge DATA-only-Studien. |
| Gateway | Definierte Ein-/Ausgangsgrenze und Weitergabe zwischen Bereichen. Die Übertragung, Annahme eines Ereignisses und selbst gelernte Auswahlfunktion sind nicht dasselbe. |
| Encoder / Decoder | Vorgegebene Abbildung von Eingaben auf Stimulationsereignisse bzw. von beobachteten Zuständen auf Ausgabeklassen. Bei einem Lernnachweis muss der Auswerteweg vor der Testphase feststehen und Zielwissen getrennt sein. |
| Funktionserwerb | Reproduzierbare Verbesserung einer vorab bestimmten Aufgabe durch eine nachgewiesene interne Ursache, gegen geeignete vorab definierte Kontrollen. Fest verdrahtetes Logikverhalten, externe Zielzufuhr und echte adaptive Funktion sind verschiedene Aussagen. |
| Input, Sham, Ablation | Definierte Eingabe; passende Scheineinwirkung ohne den untersuchten Faktor; kontrolliertes Entfernen/Deaktivieren eines Faktors. Sie dienen einer kausalen Trennung – nicht nachträglicher Auswahl des besten Laufs. |
| Spontane Aktivität | Beobachtete modellinterne Ereignisse ohne aktuelle definierte externe Stimulation. Nach einer Eingabe wird gesondert geprüft, ob Ereignisse fortbestehen oder abklingen. Sie belegen für sich weder Lernen noch eine Funktion. |
| Gedächtnis und Replay | Speicherung, Wiederabruf und Wiedereinspielen sind zunächst Instrumente. Gedächtnis als Funktion erfordert überprüfbare, auf die Aufgabe bezogene Nutzung gegenüber geeigneten Kontrollen, einschließlich matched raw replay. |
| Embodiment | Sensorik, Handlung und Umgebung können gekoppelt werden. Synthetisches Embodiment erlaubt kontrollierte Vergleiche, ist aber keine Demonstration realweltlicher Autonomie. Open loop ohne handlungsabhängige Rückwirkung, closed loop mit definierter Rückwirkung. |
| PAN | Separater vorhandener praktischer Lern- und Netzaufbauansatz im Laborbereich; kein Beleg für kanonisch ausgerichtete CPU/CUDA-Lernsemantik. [Technische PAN-Dokumentation](../../../docs/playground/PAN_COMPLETE_ARCHITECTURE.md) |
| Externe KI und Werkzeuge | Hilfssysteme außerhalb des kausal untersuchten Netzbereichs; ihre textliche, rechnerische und retrievalbasierte Leistung muss von der internen Lern-/Ausgabefunktion getrennt bleiben. |

## Zeit, Speicher und Reproduzierbarkeit

| Begriff | Bedeutung und Prüfgrenze |
| --- | --- |
| Event / Tick / Hybrid | Unterschiedliche kontrollierte Ausführungskonzepte (Ereigniszeit, feste Zeitschritte bzw. Kombination). Gleiches Ergebnis in einer Konfiguration begründet keine allgemeine Trajektoriengleichheit. |
| RNG / Seed | Zufallszahlengenerator und Ausgangsinitialisierung. Für Restore-and-continue werden nicht nur Seeds, sondern vollständige relevante RNG- und Laufzustände benötigt. Seed-Blöcke und Wiederholungen sind nicht beliebig unabhängige Stichproben. |
| B5D / Checkpoint | Versioniertes persistentes Zustandsartefakt. Ein erfolgreiches Laden allein genügt nicht; Fortsetzung, Zustandsdigest und Persistenz aller erforderlichen Komponenten gehören in die genaue Validierung. |
| D1 / D2 / D3 | Ausführungsverträge: exakte geordnete Ereignisgleichheit; kontinuierliche Zustandskompatibilität mit festgelegter Toleranz; kausal gebundene Umgebungstrajektorie. Die getesteten Unterfälle sind separat im Hardwarebericht sichtbar. [CUDA-Vertrag](../../../docs/canonical/CUDA_BACKEND.md) |
| CPU / CUDA | Unterschiedliche Ausführungsplattformen. Ein verfügbarer GPU-Kernel, ein physischer Hardwaretest und ausgerichtete native Lernregeln sind getrennte Nachweise. |
| CI / Gate A–C | Technische Prüfungen von Code und Ausführungsverträgen. Die konkrete Anzahl, der Source-Hash und die Umgebung gehören zur jeweiligen Verifikationsakte. Kein einzelner grüner Badge ist ein wissenschaftliches Ergebnis. |
| Freeze / Manifest / Hash | Unveränderlich referenzierter Quellstand, deklarierter Versuchsvertrag und Integritätsprüfung. Ein Hash prüft Gleichheit von Bytes, nicht inhaltliche Wahrheit. Änderungen benötigen einen neuen, ausdrücklich nachvollzogenen Prüfstand. |

## Wissenschaftliche Objekte und Anspruchsgrenzen

| Begriff | Bedeutung |
| --- | --- |
| RQ / H / CLAIM | Registrierte Forschungsfrage, explizite Hypothese und begrenzte Aussage. Original-ID, Wortlaut, Status und Querverweise bleiben [im Themenregister](THEMENREGISTER.md) erhalten. |
| Protokoll / Präregistrierung | Vorgeplante Aufgabe, Kontrollen, Stichprobe, Auswertung und Akzeptanz-/Abbruchregeln. Eine dokumentierte Planung ist keine Genehmigung oder Durchführung. |
| DATA / EVID | DATA sind verwertbare protokoll- und quellgebundene Resultatartefakte. Ein EVID-Eintrag entsteht nur durch die ausdrückliche Evidenzentscheidung nach Integrität, Analyse und Review; die Dateien sind nicht automatisch gleichwertig. |
| Bestätigt / nicht bestätigt / nicht getestet | Ein positives oder negatives Ergebnis betrifft die geprüfte Bedingung; fehlende geeignete Prüfung bleibt ungetestet. Inkonklusiv bezeichnet unzureichende Entscheidungskraft bzw. eine nicht auflösbare Auswertung und ist nicht gleich Ablehnung der Hypothese. |
| `accepted_as_interpretation` | Dokumentierte Human-Review-Akzeptanz einer Interpretation. Nicht gleichbedeutend mit Akzeptanz einer wissenschaftlichen EVID. |
| Stage / Maturity | Laufzeit-, methodische oder wissenschaftliche Stufenzuordnung nach konkretem internem Vertrag. Ein interner Reifeprozentsatz ist keine Messskala für Intelligenz oder Bewusstsein. |
| H/C/U | Getrennte mehrdimensionale Beschreibungsachsen der ursprünglichen Integritäts-/Autorschaftsmethode; sie werden in [Teil VII](MANUSCRIPT.md#vii-quellen-originalität-und-verantwortung) und im Original erklärt, nicht zu einem allgemeinen Autoritäts-Score addiert. |
| Independent replication | Prüfung des vorab erklärten Testvertrags durch unabhängige Ausführende unter nachvollziehbaren Bedingungen. Eine interne Wiederholung mit frischen Seeds bleibt intern. [Einladung](../../../INDEPENDENT_REPLICATION.md) |
| Rekursive Epistemik | Untersuchung der eigenen Erkenntnis- und Korrekturprozesse anhand offengelegter Annahmen, Quellen, Entscheidungen, Experimente und Begrenzungen. Sie bildet eine eigene wissenschaftliche Achse neben dem Netzmodell. |
| Methodische Grenze / Ethik | Normative und begriffliche Aussagen benötigen eigene Kriterien, nicht vermeintliche Ersatzmessungen für Bewusstsein. Kontrolle, Unterbrechbarkeit und Vorsorge bleiben auch bei offenem ontologischem Status relevant. |
| WIP, Revision, DOI | Entwicklungsstand einer Schrift, neuer redaktioneller Stand und dauerhafter Identifikator einer konkret referenzierten Publikation. Ein Software-DOI und eine Manuskript-DOI sind verschiedene Gegenstände. |

Vollständige Definitionen und methodische Quellen: [Originalmanuskript 1.8](../2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md), [Scientific Balance](../2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md), [Seed DATA Contract](../../specifications/SEED_DATA_CONTRACT.md), [Research Integrity Gate](../../../docs/05-quality/RESEARCH_INTEGRITY_GATE.md).
