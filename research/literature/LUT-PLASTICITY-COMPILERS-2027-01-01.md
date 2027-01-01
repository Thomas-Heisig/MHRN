# Literatur-Nachtrag: zeitkodierte LUTs, lokale Plastizität und verifizierte SNN-Compiler

Stand: 01.01.2027. Quellenidentität und jeweils begrenzte Aussage anhand von
Primärtexten, Autorenarchiven und Verlags-/Publikationsmetadaten geprüft.
Dieser Nachtrag erweitert die Arbeitsfassung, nicht die Frozen 1.5, und
ändert keine MHRN-EVID-Entscheidung. Externe Befunde sind keine MHRN-Messungen.

## Einordnung und Konsequenzen für das Forschungsprogramm

**Zeitkodierung statt bloßer binärer Muster.** Izhikevich (2025, v2)
beschreibt ein konzeptionelles Programm, in dem Vergleiche der relativen
Ankunftszeiten ausgewählter Spike-Paare einen LUT-Index ergeben. Die Tabelle
liefert synaptische Werte für die nächste Stufe. Die Reihenfolge von n
verschiedenen Ereignissen besitzt theoretisch n! Permutationen; bei k
binären Paarvergleichen hat eine konkrete Tabelle höchstens 2^k Adressen.
Gleichzeitigkeit, fehlende Ereignisse, Messauflösung, Abhängigkeit der
Vergleiche, Kollisionen und Speicherbudget begrenzen die tatsächlich nutzbare
Kapazität. Die Effizienzversprechen des Manifestes sind keine gemessenen
MHRN-Ergebnisse. Für MHRN folgt eine prüfbare Alternative zu binären und
analogen LUTs: zeitgeordnete, quantisierte Latenzvektoren und feste oder
trainingsgebunden ausgewählte Ankerpaare mit gesonderter Unsicherheit.
H2Learn (Liang et al., 2022) zeigt in einer anderen Architektur LUT-basierte
Rechenelemente und Ausnutzung der Sparsität beim BPTT-basierten Training.
Das belegt weder MHRN-CUDA-Effizienz noch die Wirksamkeit lokaler Confidence-
oder Anti-Credit-Regeln.

**Drei getrennte Mechanismen der Plastizität.** Baron, Diba und Amarasingham
(2026) berichten aus einem rekurrenten Modell stabilere bidirektionale
Replay-Dynamik unter asymmetrischer anti-Hebbscher STDP. Das ist eine
modellbezogene Stabilitätswirkung, keine experimentelle biologische
Bestätigung einer Bestrafung falscher Entscheidungen. Gierlich et al.
(2026) untersuchen Spike-based Alignment Learning (SAL), das in den
geprüften reziproken Netzen lokale Gewichtsausrichtung durch
Spike-Timing-Statistik und Rauschen erreicht. SAL ist eine Ergänzung
zur funktionellen Lernregel, nicht gleichbedeutend mit vollständigem
Verzicht auf Fehler-Backpropagation. MHRN sollte intrinsische
Anti-Hebbian-Stabilisierung, negatives explizites Reward-Credit und
reziproke Gewichtsausrichtung getrennt vergleichen, einschließlich
Neutral-/Shuffled-/No-Learning-Kontrollen. Die trainierbare
Signalhierarchie muss zeigen, woher Fehler- und Feedbacksignale stammen.

**Komposition und Zeitmaßstab.** Maes, Barahona und Clopath (2021)
verwenden getrennte schnellere und langsamere dynamische Pfade zur
Lernbarkeit von Motiven und deren Reihenfolge. Ihre Resultate motivieren
den Vergleich mit MHRNs referenzbasierter Hierarchie. Geschwindigkeit,
Wiederlernen, Robustheit, tatsächlich neue Kombinationen und Kosten sind
zu messen; eine Indexstruktur ist nicht ohne Messung speichereffizienter.

**Compiler und Ausführungsparität.** García Gener und Rollón de Pinedo
(2026) beschreiben SNN-MLIR mit NIR-Import, typisierter Zwischenrepräsentation
und C11-Lowering für feedforward CPU-Netze. Ihre beiden geprüften
Float32-Modelle stimmen mit ihren Referenzen überein; int8-Ausgaben sind
zwischen x86 und X-HEEP gleich, weichen aber je nach Modell vom Float32-
Referenzwert ab. Daraus folgt ein prüfbarer MHRN-Vertrag für explizite
Datentypen, Präzision, Quantisierung, Tick- und Ereignisreihenfolge,
CPU-/CUDA-Referenzen sowie separate numerische und funktionale Toleranzen.
Es ist kein Beleg für CUDA, rekurrentes Lernen oder unsere Graph-Lowerings.

**Alternative lokale Lernverfahren.** Wang et al. (2026) berichten eine
Predictive-Coding-basierte Hebbsche Trainingsmethode und eigene
Klassifikations-/Regressionsbenchmarks. Kubo (2026, Preprint) vergleicht
EP+LIF mit BP+LIF; in seiner Versuchsanordnung zeigt EP persistentere
Aktivität, BP sparsere Spikes. Beide Ansätze sind Kandidaten für explizite
Referenzimplementierungen, nicht bereits vorhandene MHRN-Adapter.
Nallani und Shah (2025/2026, v3) untersuchen zeitlokales supervisiertes
BCI-Decoding mit schnellen und langsamen synapsenspezifischen Traces.
Konstanter Speicher bezieht sich auf die Sequenzlänge T, nicht auf
Neuronenzahl oder Gesamtgraph; das ist kein Nachweis für SSD-Speicherhierarchie.

**Neuromorphes Continual Learning.** Hajizada et al. (2025/2026, v3)
berichten CLP-SNN auf Loihi 2 mit normalisierendem Drei-Faktor-Lernen,
Neuheits-induzierter Neuronenzuteilung und Metaplastizität. In der
revidierten Fassung beträgt der berichtete Prediction/Update-Schritt
0,33 ms und 0,05 mJ auf extrahierten Merkmalen, verglichen mit Replay auf
Jetson Orin Nano 7,3-fach geringere Latenz und 341-fach geringere Energie.
Die früher genannten 113/6600-Faktoren sind nicht die Vergleichswerte des
aktuellen Abstracts. Kein Transfer dieser Zahlen auf MHRN oder RTX3060.
Getrennt zu untersuchen sind Baseline, Training, Feature-Extraktion,
Hardware, Messdefinition und Generalisierung.

Für die Glia- und Dopamin-/Serotonin-/Acetylcholin-/Noradrenalin-Module
bleibt ein direkter, kontrollierter Nachweis zur Generalisierung in MHRN offen.
CLP-SNN ist kein vierkanaliges Neuromodulator- oder Glia-Modell.

## Literaturverzeichnis (geprüfte Primärquellen)

1. Izhikevich, E. (2025). *Spiking Manifesto*. arXiv:2512.11843v2,
   31.12.2025. Konzeptioneller Preprint/Manifest, nicht konventionelle
   Forschungsstudie. [DOI](https://doi.org/10.48550/arXiv.2512.11843);
   [Version 2](https://arxiv.org/html/2512.11843v2).
2. Liang, L., Qu, Z., Chen, Z., Tu, F., Wu, Y., Deng, L., Li, G., Li, P.,
   & Xie, Y. (2022). H2Learn: High-Efficiency Learning Accelerator for
   High-Accuracy Spiking Neural Networks. *IEEE Transactions on
   Computer-Aided Design of Integrated Circuits and Systems*, 41(11),
   4782–4796. [DOI](https://doi.org/10.1109/TCAD.2021.3138347);
   [Autorenfassung](https://arxiv.org/abs/2107.11746).
3. Baron, L., Diba, K., & Amarasingham, A. (2026). The Role of Plasticity
   in Replay: Stability Through Anti-Hebbian Rules. *Hippocampus*, 36,
   e70089. [DOI](https://doi.org/10.1002/hipo.70089);
   [Volltext](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069501/).
4. Gierlich, T., Baumbach, A., Kungl, A. F., Max, K., & Petrovici, M. A.
   (2026). Spike-based alignment learning solves the weight transport
   problem. *Nature Communications*, 17, 8699.
   [DOI](https://doi.org/10.1038/s41467-026-74460-8);
   [Volltext](https://pmc.ncbi.nlm.nih.gov/articles/PMC13490435/).
5. Maes, A., Barahona, M., & Clopath, C. (2021). Learning compositional
   sequences with multiple time scales through a hierarchical network
   of spiking neurons. *PLoS Computational Biology*, 17(3), e1008866.
   [DOI](https://doi.org/10.1371/journal.pcbi.1008866).
6. García Gener, A., & Rollón de Pinedo, A. (2026). SNN-MLIR: An MLIR
   Dialect for Compiling Neuromorphic SNNs from NIR to Bare-Metal C.
   arXiv:2606.09213v1, Preprint.
   [DOI](https://doi.org/10.48550/arXiv.2606.09213);
   [Volltext](https://arxiv.org/html/2606.09213v1).
7. Wang, H., Xiong, X., Lan, M., Chu, Y., Jiang, Z., Santosh, K. C.,
   Wang, S., & Zhong, R. (2026). PC-SNN: Predictive coding-based local
   Hebbian plasticity learning in spiking neural networks.
   *Neurocomputing*, 683, 133421.
   [DOI](https://doi.org/10.1016/j.neucom.2026.133421).
8. Kubo, Y. (2026). Equilibrium Propagation with Predictive Learning in
   Leaky Integrate-and-Fire Spiking Neural Networks. bioRxiv, v1,
   Preprint. [DOI](https://doi.org/10.64898/2026.05.19.726261).
9. Nallani, S. V. C., & Shah, S. (2026). Dual-Timescale Hebbian
   Accumulators for Online Spiking Neural Network Decoding in
   Intracortical Brain Machine Interfaces. arXiv:2509.14447v3,
   09.04.2026 (Erstfassung 17.09.2025). Preprint, keine ICLR-Annahme
   nachgewiesen. [Version 3](https://arxiv.org/abs/2509.14447v3);
   [DOI](https://doi.org/10.48550/arXiv.2509.14447).
10. Hajizada, E., Rager, D., Shea, T., Campos-Macias, L., Wild, A.,
    Hüllermeier, E., Sandamirskaya, Y., & Davies, M. (2026).
    Online Continual Learning on Intel Loihi 2 via a Co-designed
    Spiking Neural Network. arXiv:2511.01553v3, 20.10.2026
    (Erstfassung 03.11.2025). Preprint.
    [Version 3](https://arxiv.org/abs/2511.01553v3);
    [DOI](https://doi.org/10.48550/arXiv.2511.01553).

## Nicht als Befund zitieren

- **CortexZero / Zenodo**: ein gleichnamiges öffentliches LLM-Help-Engine-
  Projekt gefunden, aber kein identifizierter Zenodo-Beleg der behaupteten
  neuronalen Regionenarchitektur. Quarantäne bis eindeutiger DOI/Autoren.
- **NeuroCUDA/NeuroKora**: Software-Metadaten belegen Angebote, keine
  verifizierte MHRN- oder allgemeine Hardwareparität. Weitere Prüfung
  eines exakten, versionierten technischen Berichts erforderlich.
- **Triton-Pass-Analyse**: kein eindeutiger zitierbarer spezifischer
  SNN-Primärtext im vorgelegten Hinweis. Nicht als Befund behandeln.
- **Distill Walker2d GitHub Issue**: nicht hinreichend identifiziert,
  keine Grundlage für die universelle Notwendigkeit lokaler Regeln.
- Die Behauptung, alle vier Neuromodulatoren hätten gesicherte
  SNN-Generalisierungsvorteile, bleibt unbewiesen.

## Prospektive Forschungsfragen (R7, nicht registriert oder ausgeführt)

R7a: Binary vs. relative latency LUT vs. analog fuzzy LUT, identisches
Budget, Trainings-/Validierungs-/Holdout-Splits, auch Gleichstände,
Nicht-Spikes, Timing-Jitter, adversariale Reihenfolgen und extrapolierte Fälle.
R7b: Intrinsische Anti-Hebbian-STDP vs. signed reward/eligibility vs. SAL
alignment and combinations, separate matched controls and error pathways.
R7c: Repeated motifs and unseen syntax, compare emergent ID references with
independent fast/slow plastic paths, measure memory, relearning, transfer.
R7d: Typed IR float/quantized CPU then CUDA, exact frozen tick contract,
delays, state and error; refuse unsupported lowering, measure drift.
R7e: STDP vs. predictive coding vs. EP vs. surrogate gradient vs. dual-trace
rules where adapters are verified; held-out task quality, energy, sparsity,
and total state cost. R6 50 Hz deadline applies after correctness.
R7f: Optional novelty neurogenesis, metaplasticity, memory-tier retention and
ablation of neuromodulator/glia channels, with identical budgets and no held-out
target leakage.

These are prospective comparisons; no external source justifies skipping
review, matching, or the user's requirement for integrated functionality.

Maschinenlesbarer Export der zehn Nachweise: [BibTeX](lut_plasticity_compilers_2027.bib).
