# Kontinuierliche Dynamik und wissenschaftliches Gesamtwerk
Arbeitsnachtrag 2027-01-01. Konzeption und prospektive Prüfungen, kein neuer Befund.

## Modellprämisse und wissenschaftliche Grenze
MHRN soll nicht einfach Boolesche Gatter mit dekorativen Analogwerten verbinden. Die Forschungsfrage ist, ob dynamische, graduelle, verrauschte, kontextabhängige Zustände durch diskrete Rechneroperationen so angenähert werden können, dass stabile, adaptive und hierarchische Funktionen entstehen. Als Architekturhypothese: **kontinuierliche Dynamik, digital angenähert**. Der tatsächliche Rechnerzustand bleibt endlich und digital: z.B. sind 65.536 mögliche 16-Bit-Werte diskrete Quantisierung, nicht mathematische Kontinuität. Ein Spike kann trotzdem ein diskretes Ereignis sein. Eine erfolgreiche Softwareapproximation beweist weder biologische Identität noch Bewusstsein.

| Dimension | Operationalisierung, zunächst zu verifizieren |
|---|---|
| Gradueller Zustand | Fuzzy-LUT, numerische Auflösung, separate Membership, Spike und Wahrscheinlichkeit |
| Rauschen | input_noise_sigma, population_noise_sigma, sandbox_sensor_noise; getrennte Seeds, explizite Verteilung, rauschfreie Referenz |
| Drift | homeostasis, energy_recovery_rate, weight_decay; kontrollierte Zustandsdynamik, keine universelle Driftbehauptung |
| Kontext | credit_timebase, feedback_source, novelty_policy; kausale Historie, keine Ziel-Leckage |
| Störung | stimulus_perturbation, dropout/lesion, dimension ablation; deklarierte Einwirkung, dokumentierte Regeneration |
| Nicht-Ereignis | correct_negative_evidence, omission_policy, negative_evidence; nur bei definiertem Zeitfenster und Beobachtbarkeit; zensierte/fehlende Daten gesondert |
| Unschärfe | abstain, min_membership, decision_threshold; unterschiedliche Kosten von falsch positiv/negativ/Enthaltung |
| Zeit | clock_mode, EVENT_ONLY/TICK_ONLY/HYBRID_AUTO, dual_clock_status; reale Zeit, logische Zeit und Ausführungszeit trennen, explizite Delay- und Scheduler-Semantik |

Die genannten Namen stammen aus der Forschungsplanung, nicht aus einer vollständigen Bestätigung ihrer Runtime-Wirkung. Konfigurationsfelder sind auf ihre tatsächliche Implementierung, ihre Wirkung im Signalpfad und ihre Backend-Parität zu prüfen. Deklarierte Störungen sind Datenpunkte; Abstürze, beschädigte Daten oder unkontrollierte Messfehler bleiben invalid und sind keine wissenschaftliche Evidenz.

## Prospektive Forschungsfragen R10
- **R10a:** Konvergenz numerischer Approximation. Kontrollierte Varianten von Auflösung und Zeitschritt, identische physikalische Modellparameter/Stimuli; Spike-Zeitabweichung, Zustandsfehler, Funktionsgüte, Rechenaufwand. Referenz und Toleranzen vorher definieren.
- **R10b:** Rauschen und Drift. Rauschfrei, definierte Rauschstärken, Drift/Decay/Regulation isoliert und zusammen; Stabilität, Erinnerungsleistung und Anpassung mit unabhängigen Seeds. Kein nachträgliches Tuning anhand des Holdouts.
- **R10c:** Resilienz. Deklarierte Perturbationen, Läsionen, Neuron-Dropout und Dimensionsablation; Recovery-Zeit, Funktionsverlust, Wiederlernen; Vergleich zur ungestörten Kontrolle.
- **R10d:** Nicht-Spikes, negative Credit- und Abstention-Semantik. Beobachtungsfenster, erwartete Ereignisse, zensierte/missing Daten; Fehlalarme, Auslassungen, TN/FP/FN/TP und Kalibration. Überprüfen, ob ein ausbleibender Spike wirklich informativ ist.
- **R10e:** Event-/Tick-/Hybrid-Zeit. Parität bei Refraktärzeit, verzögerten Ereignissen, RNG, Plastizität und Checkpoint/Restore; gemessene Leistung bei Ziel 50 Hz. Kein Überspringen von kausal relevanten Zustandsänderungen.
- **R10f:** Welche Kombination generalisiert und komponiert Funktionen bei gleichem Ressourcenbudget? Abgleich mit R7–R9 und A0; getrennte Tests für kontinuierlichen Output, Spikes und gelernte Aufgaben.

Alle R10-Fragen sind prospektiv und werden erst nach integrierter Konfiguration und kontrollierten Freigabekriterien ausgeführt. Quellenanschluss: [verifizierte LUT/Plastizitätsquellen](literature/LUT-PLASTICITY-COMPILERS-2027-01-01.md), [adaptive Schwellen und Aktivitätsfenster](literature/ADAPTIVE-THRESHOLD-ACTIVITY-SCHEDULING-2027-01-01.md), [Related Work](RELATED_WORK.md). Keine Behauptung, dass die analoge Modellprämisse neu ist.

## Struktur des wissenschaftlichen Gesamtwerks (Buchprojekt)
Ziel: vollständige, kohärente Monographie mit unabhängigen Lesepfaden und zitierbaren Vertiefungen; vorhandene Forschungsziele und Nebenstränge bleiben erhalten.

1. **Hauptband – Theorie, Motivation und Forschungsfragen:** Grundlagen, Begriffsdefinitionen, Historie, zentrale Hypothesen und Grenzen; kurze Übersichten und grafische Signal-/Netzmodelle.
2. **Architekturband – von Zelle zum System:** Neuronenmodelle (LIF, Izhikevich, HH, PAN und weitere tatsächliche Modelle), Synapsen, Plastizität, Fuzzy-LUT, Credit, Zeit, Kontext, Embodiment, hierarchischer Speicher, rechnerische Annäherung; Forschungsfragen und Status je Mechanismus.
3. **Methoden- und Experimentband:** Protokolle, Baselines, Proofing, PAN, explorative und archivierte Läufe, reproduzierbare Ressourcenmessung, Daten-/Evidenz-/Review-Trennung, inklusive negativer Resultate und offene Fragen. Keine erfundenen Erklärungen für Fehlversuche.
4. **Vertiefungsstränge:** eigene, inhaltlich vollständige Kapitel bzw. Arbeitspapiere zu 5D-Topologie, Signalhierarchie, Lernen/Generalisierung, Speicher und Zeit, Embodiment/Ethik, Epistemik und weiteren tatsächlich im Projekt vorhandenen Strängen. Gemeinsame Definitionen statt mehrfacher Kopie.
5. **Technische Referenz:** Installation, zentrale Konfiguration, API, Signalgraph, CPU/CUDA-Status, Betrieb, reproduzierbare Versuche, Troubleshooting; nicht mit Theorie vermischen.
6. **Nachschlagewerk:** vollständiges Quellenverzeichnis, RQ/Hypothesen/Claims-Konkordanz, Run-ID, Version, Rohdaten, Abbildungsverzeichnis, Glossar, Index; aus einer einzigen kanonischen Quelle generieren, Querverweise prüfen.
7. **Publikationsableitungen:** aus belegten Resultaten eigenständige Artikel (Lernfunktion; Referenzhierarchie; Speicher und Performance; Reproduzierbarkeit/Methodik) statt das Gesamtwerk als einzelnes überladenes Paper. Neuheit und Evidenz pro Artikel separat prüfen, keine Publikation vor Abschluss und Autorenfreigabe.

Der Roadmap-Stand bleibt als Arbeitsplan, der Buchumfang wird erst nach Bestandsaufnahme bestimmt. [Publikations-Abnahmepunkte](PUBLICATION-ROADMAP-2027-01-01.md).
