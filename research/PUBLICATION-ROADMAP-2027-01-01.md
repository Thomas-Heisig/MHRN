# MHRN – Forschungsabschluss, Neuheitsprüfung und Publikationsstrategie
Arbeitsplanung 2027-01-01. Keine Publikation vor Abschluss und Autorenfreigabe.

## Drei eigenständige Beitragskandidaten (nicht nachgewiesene Neuheit)

| Kandidat | Abgrenzung / Gegenhypothese | Prüfaufgabe und Messung |
|---|---|---|
| Einmalspeicherung, Index-Hierarchie und Promotion durch Wiederholung | Hierarchische Komposition existiert (Maes et al. 2021; siehe RELATED_WORK), ebenso Deduplication, symbolische Referenzen und Dictionaries. Keine Prioritätsbehauptung. | R9a: Referenz-DAG vs kopierte Repräsentationen vs deduplizierte Baseline; spontan gebildete Motive, Wiederholung, neue Komposition, Versions-/Referenzintegrität, Wiederabruf, tatsächliche Bytes inklusive Index/GC/Metadaten. |
| Vier Lernfälle mit Confidence pro LUT-Eintrag, einschließlich TN | Anti-Hebbian, reward/eligibility und diskriminatives Lernen sind bekannt; TN ist nicht der einzige Schutz vor Übergeneralisierung. | R9b: matched STDP, signed reward, TP/FP/FN ohne TN, volle vier Fälle. Separates Trainingsfeedback, keine Testlabels; balanced accuracy, false positive rate, calibration, forgetting, rejection, class imbalance; Ablation confidence und width. |
| VRAM/RAM/SSD-Tiering nach Aktivität | Cache-, Paging- und Speichermanagement sind etabliert. Selten aktive Zustände können trotzdem kausal wichtig sein; Spike-Frequenz allein reicht nicht. | R9c: GPU-only, RAM offload, LRU und activity-aware, gleiche vollständige Netzzustände; state/trace parity, Replay, DMA/I/O, Pagefaults, Tail Latency, Bytebudget je Zustand und Deadline-Fehler bei 50 Hz; Test seltener Reaktivierungen. |

R9d: faktorielle Ablation der Integration (Fuzzy-LUT, signed plasticity, confidence, modulierte Schwelle, Referenzhierarchie, tiered storage) gegen einzelne Mechanismen und faire Baselines. Quantität von Konfigurationsparametern ist kein Nachweis eines Beitrags. Keine Aussage, dass die Kombination nirgends existiert, bis systematische Literaturrecherche und Gegenbeispiele geprüft sind.

Die sechs Komponenten sind **Architekturhypothesen**, kein Beweis autonomen Lernens, Denkens, biologischer Plausibilität oder Überlegenheit. Negative und begrenzte Befunde bleiben vollständig mit Run-ID, Version, Rohdaten, Protokoll und Review erhalten. GEN001-V2 und V84 entsprechend ihren Originalprotokollen zitieren. A0-Teilabbruch 299/552 als Teilmessung behandeln; spätere vollständige Wiederholung (552/552) getrennt mit Provenienz dokumentieren. Nicht als unabhängige Replikation werten.

## Reihenfolge und Abnahmepunkte

1. Vollständige Oberfläche: zentrale Konfiguration und tatsächliche Signalhierarchie, Lesepfade/Tutorial, Funktions- und Konfigurationsinventar. Status je Option: konfigurierbar, CPU-Referenz, native Runtime, CUDA, verifiziert. Keine scheinbar funktionsfähigen Bedienelemente.
2. Forschungsarbeit vollständig: zentrale Übersicht, alle Fragen/Hypothesen, nachvollziehbare Quellen, Diagramme und Rohdaten, sprachliche Redaktion, Widersprüche, negative Ergebnisse und Einschränkungen. Archiv und ursprüngliche Fragestellungen bleiben erhalten.
3. Experimentabschluss: vollständiges Protokollregister einschließlich archivierter, explorativer, PAN, Proofing und weiterer Modelle. Jede Forschungsfrage erhält eine evidenzgebundene Antwort ("beantwortet", "nicht gestützt", "offen mit Grund"); blockierte/invalide Läufe ausdrücklich mit Ursache. Menschliches Review durch den Autor, KI-Review getrennt. Noch fehlende Implementierung bleibt sichtbar. Keine erzwungenen Erfolge.
4. Integrationsprüfung: eingefrorenes Protokoll, Baselines, Holdout, mehrere Seeds, Reproduzierbarkeit auf CPU und CUDA soweit verfügbar, Laufzeit-/Speicherbilanz und Skalierung. Erst dann Kandidatenauswahl und große Simulation. Unabhängige Replikation anstreben.
5. Publikationspaket: überprüfte Literaturrecherche (Suchbegriffe, Datenbanken, Zeitraum, Ein-/Ausschluss, relevante frühere Kombinationen), Claims-Evidence-Matrix, Paper, Research-Code und Clean-Paket derselben Version, Daten/Hashes, reproduzierbares Tutorial, Software-Zitation, DOI/ORCID, Lizenz und Einschränkungen. Vorab interne Gegenprüfung und Freigabe durch Thomas.
6. Öffentlichkeitsarbeit erst nach 1–5: öffentliches Preprint/Software-Release, nachvollziehbare Demo, Fachcommunity und unabhängige Replikatoren, anschließend passende Konferenz-/Journal-Einreichung nach Prüfung der aktuellen Richtlinien. GitHub, Zenodo, ORCID, Hugging Face, eigene Website und Neurostars konsistent; externe Kommunikation und Einreichung mit Freigabe. Kein behauptetes Peer-Review, keine AGI- oder Denkbehauptung aus neuronaler Aktivität allein.

## Vorläufige wissenschaftliche Positionierung

Das Projekt untersucht, ob eine referenzbasierte hierarchische Speicherstruktur, graduelle LUT-Ausgaben und vorzeichenbehaftetes Lernen gemeinsam robuste, reproduzierbare Funktionen auf Standard-Hardware ermöglichen. Es prüft getrennt, ob aktivitätsorientiertes Speicher-Tiering die Ressourcen bei unverändertem kausalem Verhalten senkt. Diese Fragestellung ist prüfbar; der Nutzen und die Neuheit der Kombination sind zum Zeitpunkt dieser Planung nicht gesichert.

Literatur: [RELATED_WORK](RELATED_WORK.md), [LUT und Plastizität](literature/LUT-PLASTICITY-COMPILERS-2027-01-01.md), [Adaptive Schwelle und Zeitfenster](literature/ADAPTIVE-THRESHOLD-ACTIVITY-SCHEDULING-2027-01-01.md).

## Gesamtwerk und R10

[Kontinuierliche Dynamik, neue Forschungsfragen und Buchstruktur](CONTINUOUS-DYNAMICS-AND-BOOK-2027-01-01.md). Das Gesamtwerk wird modular gegliedert; Fachartikel entstehen anschließend aus belegten Teilresultaten.

## Externe Benchmarks und Kooperation

[Vergleichsregister und R11-Benchmark-Gate](EXTERNAL-BENCHMARKS-2027-01-01.md): faire Reproduktion, anschließende gemeinsame Messungen, Kontakt zu Forschenden erst nach Ergebnisprüfung.

## Simulator-Interoperabilität

[MHRN als offenes Simulations- und Benchmarklabor, R12](SIMULATOR-INTEROPERABILITY-2027-01-01.md): vollständiges Funktionsinventar, Adapter, Backend-Parität, offene Exportformate und unabhängige Auswertbarkeit.

## Kritische Verbesserungsprioritäten

[Funktionsnachweis, CUDA-Parität, Ablation und externe Replikation](CRITICAL-IMPROVEMENT-GATE-2027-01-01.md). Ziel ist Fortschritt anhand von Ergebnissen, nicht mehr Prozess. Vorhandene negative und invalide Befunde unverändert erhalten.
