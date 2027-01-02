# Optionaler Dirty-Snapshot-Cache – vorläufiger CPU-Optimierungskandidat

Benchmark RQ-TIER-002: 5.000 Neuronen >89 Hz im Durchschnitt, jedoch 8 Deadlineverletzungen; 10.000 Neuronen ~42 Hz. Der native Pfad sortiert die vollständigen Dirty-ID-Mengen in jedem StepResult erneut. Das ist eine konkret überprüfbare Optimierungshypothese, keine gemessene Ursache.

Die optionale Cache-Variante vergleicht den vollständigen Inhalt der unverändert geführten Mengen. Nur bei exakter Gleichheit wird das bisherige sortierte unveränderliche Tuple wiederverwendet; bei jedem Unterschied einschließlich gleich großer Ersetzungen wird neu sortiert. Kein verlorener Dirty-Eintrag, keine Reduktion der Zustandsdaten, keine Abschaltung von Invarianten, Hooks, Event- oder Zeitlogik. Standard aus, keine persistierten Cache-Zustände.

Prospektiver gepaarter Benchmark (noch nicht ausgeführt): drei neue Seeds 42301–42303 (Kollisionsprüfung ausstehend), 5k und 10k Neuronen, vier Kanten pro Neuron, gleiches Eingangsschema und gleiche Debug-Invarianten, Cache aus/an, je zwei gegenbalancierte Wiederholungen, 24 Arme. 32 Warmup + 256 gemessene Ticks je Arm, getrennte untimed native Paritätsprüfung aller StepResult-Felder außer physischer Laufzeit, vollständige kanonische Zustandsdigests bei Start und Ticks 32/96/160/224/288. Keine tickweise Digest-Arbeit in der Zeitmessung, keine Veränderung der Firmware. Ziel: exakt gleiche Zustände/Spikes/Events/Dirty-Listen und messbare Laufzeitreduktion bei quantifiziertem RAM-Aufwand; Null-Deadline-Kriterium separat, keine 50-Hz-Behauptung vor neuem Lauf. Native CUDA getrennt. Noch nicht in Core aktiviert oder im bestehenden Release freigegeben.

Die konkrete Runner-Fassung verwendet pro gegenbalanciertem Arm ein frisches Netzwerk im selben lokalen Prozess; RSS enthält daher eventuell den zurückbehaltenen Python-Allocator. Zeitmessung und vollständige untimed Parität bleiben getrennt. Dies ist ein prospektiver Engineering-Vergleich, nicht der frühere Tier50-Originalbenchmark.


## V2 alternative after V1 QA stop

V1 was stopped before freeze and before any measurement by 14 existing locked benchmark checks, correctly rejecting changed src/core/network.py. The exact V1 commit and failed logs remain preserved. V2 restores the original locked file byte-for-byte, uses an explicit OrderedDirtySet adapter only in the experimental benchmark, and lets native sorted() run as before (still allocating the output). Fresh seeds 42401-42403, same matched design and strict criteria, new plan SHA 28246b743018b94c692fcad9e7cd130487b61a0a33ae897632c84a5c522ce490. No V1 seed or measurement reused. This is not a canonical runtime integration or a benchmark result.
