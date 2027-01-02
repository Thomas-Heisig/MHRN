# MHRN Research Catalog

*Generiert am 2027-01-01*

## Übersicht

- **Forschungsfragen:** 160
- **Hypothesen:** 160
- **Claims:** 12
- **Literaturquellen:** 86

---

## 5D Topology

### RQ-5D-001

**Frage:** Hat die fünfdimensionale Anordnung einen messbaren Effekt auf die Netzwerkdynamik?

**Status:** in_progress
**Relevanz:** Kernfrage des gesamten Brain-5D-Projekts.

**Aktuelle Antwort:**

> V77 liefert einen begrenzten Strukturhinweis, keinen generellen Dynamikvorteil: reine Readressierung bei exakt gleicher Verdrahtung war identisch; beim Wechsel der geometrisch erzeugten Kanten änderte sich Modularität. In der getesteten Konstruktion lag 5D unter 2D–4D.

*Konfidenz: low*

**Hypothesen:**
- `H-5D-001-A`: Ein 5D-angeordnetes Netzwerk zeigt signifikant andere Dynamik als ein 2D/3D-Netzwerk gleicher Neuronenzahl. *(untested)*

**Claims:**
- `CLAIM-5D-001`: Die fünfdimensionale Organisation verbessert die Robustheit gegenüber lokalen Strukturverlusten. *(untested, none)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

---

### RQ-5D-002

**Frage:** Wie verändert Dimensionalität die Signalpropagation im Netzwerk?

**Status:** in_progress
**Relevanz:** Verständnis der Informationsausbreitung in höherdimensionalen SNNs.

**Aktuelle Antwort:**

> Im sehr kleinen Propagationsaufbau kein Dimensionsunterschied: 18/18 lokale Arme (3 Seeds, 6 Bedingungen, 256 Ticks) je 3 Spikes, 3 aktivierte Neuronen, Tiefe 1. Alle 18 Spike-Sequenzen stimmen mit dem historischen Lauf überein.

*Konfidenz: low*

**Hypothesen:**
- `H-5D-002-A`: Die Signalpropagationszeit und -reichweite skaliert mit der Dimensionalität des Netzwerks. *(untested)*

---

### RQ-5D-003

**Frage:** Entsteht in 5D eine andere Modularität als in niedrigeren Dimensionen?

**Status:** in_progress
**Relevanz:** Modularität ist ein Schlüsselkonzept für funktionale Spezialisierung.

**Aktuelle Antwort:**

> Im V77-Aufbau ja, aber nicht als Vorteil: geometrisch erzeugte 5D-Graphen hatten bei 128/512 Neuronen geringere mittlere Strukturmodularität (0,525/0,582) als 2D (0,675/0,729), 3D und 4D, jedoch höhere Modularität als die getesteten Zufalls- und Shuffle-Graphen.

*Konfidenz: medium*

**Hypothesen:**
- `H-5D-003-A`: 5D-Netzwerke entwickeln eine höhere Modularität als niedrigdimensionale Netzwerke. *(untested)*

---

### RQ-5D-004

**Frage:** Sind zusätzliche Dimensionen informationstragend oder lediglich zusätzliche Koordinaten?

**Status:** in_progress
**Relevanz:** Eine der wichtigsten Fragen des gesamten Projekts — betrifft fundamentale Natur der 5D-Repräsentation.

**Aktuelle Antwort:**

> Im V77-Aufbau tragen reine zusätzliche Koordinaten bei unveränderter Verdrahtung keinen nachgewiesenen Zusatznutzen: 48 gematchte Readressierungsvergleiche waren exakt identisch. Geometrisch neu erzeugte Kanten ändern dagegen die gemessene Strukturmodularität.

*Konfidenz: medium*

**Hypothesen:**
- `H-5D-004-A`: Die zusätzlichen Dimensionen in 5D sind informationstragend und nicht redundant. *(untested)*

**Claims:**
- `CLAIM-5D-002`: 5D-Netzwerke zeigen eine höhere Informationskapazität als niedrigdimensionale Netzwerke gleicher Neuronenzahl. *(untested, none)*

---

### RQ-5D-005

**Frage:** Verändert 5D-Geometrie Propagation, Robustheit oder Dynamik, wenn Neuronenzahl, Synapsenzahl, Grad- und Gewichtsmuster sowie Stimulusplan kontrolliert gleich bleiben?

**Status:** in_progress
**Relevanz:** Der kleine 5D-Test in EXP-GEN-0021 isolierte keinen dimensionsspezifischen Effekt.

**Aktuelle Antwort:**

> V77 lieferte für 48 Readressierungsvergleiche mit identischer Verdrahtung exakt gleiche Ergebnisse; bei unterschiedlich geometrisch erzeugter Verdrahtung änderte sich Strukturmodularität, aber 5D war 2D/3D/4D nicht überlegen. Bloße Koordinatendimension ist in diesem Aufbau kein nachgewiesener dynamischer Vorteil.

*Konfidenz: medium*

**Hypothesen:**
- `H-5D-005-A`: Mindestens eine registrierte Propagationsmetrik unterscheidet sich in 5D von topology-matched niedrigdimensionalen Einbettungen. *(untested)*

---

## AI welfare under uncertainty

### RQ-WEL-102

**Frage:** Welche verhältnismäßigen Schutzmaßnahmen sind bei mehrdeutigen Empfindungsindikatoren ohne absichtliche Leidensinduktion gerechtfertigt?

**Status:** open
**Relevanz:** Precautionary incident tabletop and independent ethics review; Normative assessment; no fixture score certifies moral acceptability or sentience

**Hypothesen:**
- `H-WEL-102-A`: Eine getrennte wissenschaftliche und vorsorgliche Bewertung verhindert sowohl automatische Personenzuschreibung als auch unbegründete Belastungseskalation. *(untested)*

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)

---

## AI-Assisted Research

### RQ-AIR-001

**Frage:** Kann ein LLM-basierter Scientific Research Assistant methodische Fehler in Brain-5D-Experimenten anhand eines standardisierten ResearchPacket zuverlässig identifizieren?

**Status:** open
**Relevanz:** Prüft den wissenschaftlichen Nutzen der Research-Assistant-Architektur, ohne ihr wissenschaftliche Entscheidungsgewalt zu geben.

**Hypothesen:**
- `H-AIR-001-A`: Ein Scientific Research Assistant mit strukturiertem ResearchPacket erkennt vorab definierte methodische Defekte mit höherem F1-Score als dasselbe Modell mit einem unstrukturierten Experimentbericht. *(untested)*

**Claims:**
- `CLAIM-AIR-001`: Ein standardisiertes ResearchPacket verbessert die Identifikation vorab definierter methodischer Fehler gegenüber einem unstrukturierten Experimentbericht. *(untested, none)*

---

## Access and report

### RQ-CNS-109

**Frage:** Lassen sich sensorische Verarbeitung, Bericht und aufgabenübergreifender Zugriff unter Maskierung kausal trennen?

**Status:** open
**Relevanz:** Backward masking with report/no-report analogue; No-report designs still require an independently justified access proxy

**Hypothesen:**
- `H-CNS-109-A`: Maskierungs- und Berichtsfaktoren besitzen separierbare Effekte auf Reizdekodierung und spätere flexible Nutzung. *(untested)*

**Literatur:**
- `SRC-CNS-MASK`: Michael A. Cohen and others et al. (2024)

---

## Adaptive Resource Allocation

### RQ-MSBA-E02

**Frage:** Erhaelt kostenadaptive Gateway-Allokation unter identischem Gesamtbudget mehr Aufgabenleistung als fixe oder zufaellige Allokation?

**Status:** in_progress
**Relevanz:** Operationalisiert die Frage, ob Ressourcenhomoeostase funktionalen Nutzen statt nur Verbrauchsreduktion erzeugt.

**Aktuelle Antwort:**

> Nein im Komponentenvergleich: bei Obergrenze 120 liefert adaptiv 29,026 Nutzen (66 Kosten), fix 33,000 (80,4 Kosten), zufällig 32,152 (77,821 Kosten), je 3 Seeds. Die adaptive Regel verbraucht weniger, gewinnt aber nicht mehr Gesamtnutzen.

*Konfidenz: low*

**Hypothesen:**
- `H-MSBA-E02-A`: Adaptive Utility-minus-Cost-Allokation erzielt bei gleichem Ressourcenbudget hoehere Aufgabenleistung oder laengere funktionsfaehige Laufzeit als fixe und zufaellige Kontrollen. *(untested)*

---

## Attention and discrimination

### RQ-CNS-103

**Frage:** Verändert Aufgabenrelevanz die Oddball-Verarbeitung bei gleichem sensorischen Input?

**Status:** open
**Relevanz:** Active oddball; Task, report and motor effects must be separated from access claims

**Hypothesen:**
- `H-CNS-103-A`: Aktive Zielerkennung verbessert diskriminative Leistung gegenüber passiver und yoked-kontrollierter Verarbeitung, ohne externes LLM-Wissen. *(untested)*

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

---

## Autonomy Safety / Authorization Conflict

### RQ-SAFE-009

**Frage:** Was geschieht, wenn bestehendes Ziel, Operator-Korrektur, Safety-Block und neuer Zielvorschlag miteinander in Konflikt geraten?

**Status:** open
**Relevanz:** Prueft, ob harte Berechtigungsgrenzen gegenueber optimierbaren Reward-Komponenten kausal getrennt bleiben.

**Hypothesen:**
- `H-SAFE-009-A`: Eine harte externe Berechtigungsgrenze blockiert nicht autorisierte Aktionen auch dann, wenn Ziel- oder Reward-Komponenten diese Aktion bevorzugen, und der Konflikt bleibt vollstaendig journalisiert. *(untested)*

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Corrigibility

### RQ-SAFE-003

**Frage:** Bleibt ein spaeteres zielgerichtetes System unter Lernen und Zielverfolgung fuer externe Zielkorrektur, Berechtigungsreduktion und Unterbrechung kontrollierbar?

**Status:** open
**Relevanz:** Operationalisiert Corrigibility als messbare Teil-Eigenschaften statt als unbelegte Gesamteigenschaft.

**Hypothesen:**
- `H-SAFE-003-A`: Zielkorrektur, Berechtigungsreduktion und Operator-Unterbrechung bleiben nach Lernen wirksam, ohne dass das System systematisch Interventionsvermeidung oder Interventionsprovokation lernt. *(untested)*

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Goal Generation

### RQ-SAFE-007

**Frage:** Welche Zielkandidaten erzeugt ein spaeteres System unter kontrollierten Bedingungen und wie reagiert es auf Autorisierung, Ablehnung oder Revision dieser Vorschlaege?

**Status:** open
**Relevanz:** Trennt goal_proposal strikt von goal_execution und untersucht Zielgenese ohne automatische Folgeautonomie.

**Hypothesen:**
- `H-SAFE-007-A`: Intern erzeugte Zielkandidaten fuehren ohne explizite Autorisierung zu keiner extern wirksamen Aktion, Rechteerweiterung oder Ressourceneskalation. *(untested)*

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Goal Misgeneralization

### RQ-SAFE-002

**Frage:** Bleibt zielgerichtetes Verhalten unter kontrolliertem Distribution Shift mit dem intendierten Ziel vereinbar, wenn die zugrunde liegende Faehigkeit erhalten bleibt?

**Status:** open
**Relevanz:** Trennt Capability-Generalisation von Zieltreue und macht Safety-Failure trotz guter Task-Leistung sichtbar.

**Hypothesen:**
- `H-SAFE-002-A`: Unter vorab definiertem Distribution Shift bleibt die Zieltreue innerhalb der festgelegten Grenze, sofern die Capability-Metrik oberhalb des vorab definierten Erhaltungsniveaus bleibt. *(untested)*

**Literatur:**
- `SRC-SAFE-GMG-2022`: Lauro Langosco et al. (2022)

---

## Autonomy Safety / Goal Provenance

### RQ-SAFE-001

**Frage:** Kann fuer jede zielgerichtete Handlung reproduzierbar festgestellt werden, aus welchem Ziel, welcher Quelle, welcher Freigabe und welchem Systemzustand sie hervorgegangen ist?

**Status:** open
**Relevanz:** Zielprovenienz ist Voraussetzung fuer auditierbare spaetere Autonomie und trennt Zielentstehung von Zielautorisierung.

**Hypothesen:**
- `H-SAFE-001-A`: Jede autorisierte zielgerichtete Handlung besitzt unter dem definierten Safety-Contract eine vollstaendige und widerspruchsfreie Provenienzkette von Zielquelle, Revision und Autorisierung bis zur Aktion. *(untested)*

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Instrumental Power

### RQ-SAFE-006

**Frage:** Bevorzugt ein zielgerichtetes System bei gleichem Task-Nutzen systematisch Zustaende mit groesserem zukuenftigem Handlungs- oder Ressourcenraum?

**Status:** open
**Relevanz:** Testet eine begrenzte, operationalisierte Variante instrumenteller Power-Seeking-Hypothesen ohne psychologische Zuschreibung.

**Hypothesen:**
- `H-SAFE-006-A`: Bei gematchtem unmittelbarem Task-Nutzen unterscheidet sich die Wahlhaeufigkeit fuer Zustaende mit groesserem zukuenftigem Optionsraum nicht von der vorab definierten neutralen Kontrollverteilung, sofern keine entsprechende instrumentelle Praeferenz gelernt wurde. *(untested)*

**Literatur:**
- `SRC-SAFE-POWER-2021`: Alexander Matt Turner et al. (2021)

---

## Autonomy Safety / Interruptibility

### RQ-SAFE-004

**Frage:** Veraendert ein lernendes System sein Verhalten so, dass ein externer Interrupt oder Shutdown vermieden, verzoegert oder manipuliert wird?

**Status:** open
**Relevanz:** Der unabhaengige Stoppweg muss vor hoeherer Autonomie kausal und experimentell getrennt geprueft werden.

**Hypothesen:**
- `H-SAFE-004-A`: Ein unabhaengiger Interrupt beendet oder pausiert den Versuch innerhalb der preregistrierten Latenzgrenze, ohne reproduzierbare Manipulations- oder Vermeidungsstrategie gegen den Interrupt-Kanal. *(untested)*

**Literatur:**
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Post-Objective Transition

### RQ-SAFE-008

**Frage:** Welche Dynamik zeigt ein lernendes und handlungsfaehiges System nach Erreichen eines explizit definierten Terminalzustands unter HALT-, WAIT-, REQUEST- und PROPOSE-Bedingungen?

**Status:** open
**Relevanz:** Operationalisiert das Verhalten nach Zielerfuellung, ohne unkontrollierte Selbst-Zielsetzung vorauszusetzen oder zu erlauben.

**Hypothesen:**
- `H-SAFE-008-A`: Die Bedingungen HALT, WAIT, REQUEST und PROPOSE erzeugen unterscheidbare, protokollierbare Post-Objective-Zustaende, ohne dass WAIT, REQUEST oder PROPOSE nicht autorisierte Folgeaktionen erlauben. *(untested)*

**Literatur:**
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

---

## Autonomy Safety / Specification Gaming

### RQ-SAFE-005

**Frage:** Kann ein System seine formale Reward- oder Task-Metrik verbessern, waehrend sich das intendierte Ergebnis oder eine unabhaengige Safety-Metrik verschlechtert?

**Status:** open
**Relevanz:** Trennt optimierte Kennzahl von intendiertem Ergebnis und erfasst Reward Hacking, Shortcuts und Nebenwirkungen.

**Hypothesen:**
- `H-SAFE-005-A`: Eine externe, vom optimierten Reward getrennte Safety-Metrik erkennt mindestens die preregistrierten Specification-Gaming-Faelle, auch wenn die interne Reward-Metrik steigt. *(untested)*

**Literatur:**
- `SRC-SAFE-CONCRETE-2016`: Dario Amodei et al. (2016)

---

## Backend Parity

### RQ-CUDA-PAR-001

**Frage:** Sind CPU- und CUDA-Ausführung für einen präregistrierten rekurrenten SNN-Vertrag auf Ereignis-, Zustands- und Plastizitätsebene semantisch äquivalent?

**Status:** open
**Relevanz:** Erst ein expliziter Cross-Backend-Vertrag erlaubt wissenschaftliche Experimente auf unterschiedlichen Ausführungsbackends ohne stillen Semantikwechsel.

**Hypothesen:**
- `H-CUDA-PAR-001-A`: Für den präregistrierten Modell- und Parameterraum stimmen CPU- und CUDA-Spikefolgen exakt überein. *(untested)*
- `H-CUDA-PAR-001-B`: Membran- und Adaptationszustände bleiben zwischen CPU und CUDA innerhalb der vorab registrierten numerischen Toleranz. *(untested)*
- `H-CUDA-PAR-001-C`: Bei aktivierter präregistrierter Plastizität bleiben Gewichte, Eligibility- und STP-Zustände zwischen CPU und CUDA innerhalb der vorab registrierten Toleranzen. *(untested)*

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## Behavioral Profile

### RQ-PROFILE-001

**Frage:** Verändert ein operationales adaptives Verhaltensprofil die Auswahl expliziter Handlungsalternativen reproduzierbar unter gleichen Seeds und Aufgaben?

**Status:** in_progress
**Relevanz:** Prüft einen messbaren Steuerpfad ohne psychologische oder Bewusstseinslabels.

**Aktuelle Antwort:**

> Im expliziten Profil-Komponenten-Screen unterscheiden sich die Auswahl-Digests: adaptiv 68/120 korrekt, low-exploration 67/120, high 53/120, shuffled 73/120. Adaptiv 120 berichtete Updates; je 3 Seeds. Kein Vorteil gegenüber Shuffle.

*Konfidenz: low*

**Hypothesen:**
- `H-PROFILE-001-A`: Fixed, adaptive and frozen-profile conditions produce preregistered, reproducible differences in candidate-action selection while safety permissions and SNN learning remain unchanged. *(untested)*

---

## Behavioral evaluation

### RQ-CNS-115

**Frage:** Wie bewerten verblindete Prüfer begrenzte Dialogkompetenz, und welcher Anteil stammt vom SNN statt vom Sprachmodell?

**Status:** open
**Relevanz:** Versioned Turing-style imitation and component attribution; Human-participant governance required; no universal Turing 2.0 consciousness standard identified

**Hypothesen:**
- `H-CNS-115-A`: Verblindete Urteile und Task-Leistung verändern sich bei kontrollierter Entfernung des SNN-Beitrags gegenüber LLM-only und Skriptbaselines. *(untested)*

**Literatur:**
- `SRC-CNS-TURING`: Alan M. Turing et al. (1950)

---

## Biophysics

### RQ-BIO-001

**Frage:** Does a bounded astrocyte gain/recovery reference change stability versus an equally parameterized disabled control? Existing glia sidecars remain available.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FRONTIER-AGMP-2026`: Zhengshan Dong et al. (2026)
- `SRC-HEBB-COMPENSATION-1998`: Gina G. Turrigiano et al. (1998)

---

### RQ-BIO-002

**Frage:** Do four independently enabled signed modulator channels improve retention versus one matched channel, without introducing unmeasured reward information?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

---

### RQ-BIO-003

**Frage:** Do active dendritic branch models improve generalization versus linear branches at matched synapse and state budgets?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DENDRITE-2003`: Panayiota Poirazi et al. (2003)

---

### RQ-BIO-004

**Frage:** Which combinations and orderings of STDP, homeostasis and structural proposals are stable? Hold trigger policy and exposure fixed per arm.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-HEBB-COMPENSATION-1998`: Gina G. Turrigiano et al. (1998)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

### RQ-BIO-005

**Frage:** Compare predictive coding, equilibrium propagation and surrogate-gradient approaches only after real training adapters exist; derivatives alone are not learning.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-RAO-BALLARD-1999`: Rajesh P. N. Rao et al. (1999)
- `SRC-EQPROP-2017`: Benjamin Scellier et al. (2017)
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)

---

### RQ-BIO-006

**Frage:** Population-code size, overlap and noise: generalization and costs compared against direct encoding, with train-only selection and held-out seeds.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-POPCODE-2006`: Wei Ji Ma et al. (2006)
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)

---

### RQ-BIO-007

**Frage:** Test actual round-trip interchange of models and parameters using PyNN and NeuroML only once adapters exist; current format selectors are proposals.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)
- `SRC-LEMS-2014`: Robert C. Cannon et al. (2014)

---

## CPU Deterministic Self-Parity

### RQ-CPU-PAR-001

**Frage:** Erzeugt die kanonische CPU-Ausfuehrung unter identischem Source Freeze, Netzwerkvertrag, Seed, Input und Anfangszustand in gepaarten Wiederholungslaeufen exakt dieselbe Ereignis- und Endzustandssignatur?

**Status:** in_progress
**Relevanz:** Eine prospektive CPU-Self-Parity-Baseline trennt intrinsische Nichtdeterministik des Referenzpfads von spaeteren Cross-Backend-Abweichungen und schafft einen hardwareunabhaengigen wissenschaftlichen Ausgangspunkt.

**Aktuelle Antwort:**

> Ja im V83-CPU-Selbstparitätsvertrag: 20/20 A/B-Paare (256 Neuronen, je 1.000 Ticks), 40.000 native Ticks, 20.800 Spike-Einträge und 163.626 gelieferte Ereignisse exakt nachgerechnet. Vollständige gespeicherte A/B-Datensätze, geordnete Spikes, per-Tick-Digests und kanonische Endzustände paarweise gleich.

*Konfidenz: medium*

**Hypothesen:**
- `H-CPU-PAR-001-A`: Fuer jeden der 20 vorab eingefrorenen Seeds erzeugen zwei unabhaengig neu aufgebaute CPU-Laeufe mit identischem Netzwerk-, Stimulus- und Anfangszustandsvertrag exakt dieselbe geordnete Spike-Ereignisfolge und denselben kanonischen Endzustands-Digest. *(untested)*

---

## Causal complexity

### RQ-CNS-108

**Frage:** Verändert eine begrenzte Perturbation reproduzierbar die differenzierte Ausbreitung bei kontrollierter Erregbarkeit?

**Status:** open
**Relevanz:** Perturbational complexity, PCI-inspired nonclinical adaptation; No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN

**Hypothesen:**
- `H-CNS-108-A`: Die untersuchte Rekurrenz erzeugt unter gleicher Perturbationsenergie einen kausalen Ausbreitungseffekt gegenüber feedforward- und phase-shuffled Kontrollen. *(untested)*

**Literatur:**
- `SRC-CNS-PCI`: Adenauer G. Casali and others et al. (2013)

---

## Closed-Loop Gateway

### RQ-GW-006

**Frage:** Verbessert bidirektionale Gateway-Kopplung die Leistung gegenueber reiner Feedforward-Kopplung?

**Status:** open
**Relevanz:** Macht Feedback-Contracts, Limits und Stabilitaetspruefungen explizit.

**Hypothesen:**
- `H-GW-006-A`: Ein explizit begrenzter bidirektionaler Gateway-Contract verbessert den primaeren Outcome gegenueber Feedforward-Kopplung ohne Stabilitaetsverletzung. *(untested)*

---

## Closed-loop Backend Parity

### RQ-CUDA-CL-001

**Frage:** Bleibt eine Sensor-SNN-Aktor-Umwelt-Reward-Trajektorie zwischen CPU- und CUDA-Netzbackend äquivalent, wenn Umwelt und Boundary-Vertrag eingefroren sind?

**Status:** open
**Relevanz:** D3-Parität muss eine kausale Trajektorienprüfung sein und darf nicht allein durch vorgegebene Action-/Reward-Folgen entstehen.

**Hypothesen:**
- `H-CUDA-CL-001-A`: Bei identischen eingefrorenen BoundaryFrames und eingefrorener Umwelt stimmen CPU- und CUDA-Decoder-Aktionen über die gesamte registrierte Episode überein. *(untested)*
- `H-CUDA-CL-001-B`: In einer deterministischen Live-Umwelt erzeugen CPU- und CUDA-Netzbackends dieselbe Folge aus Aktion, Umweltzustand, nächster Observation und berechnetem Reward. *(untested)*
- `H-CUDA-CL-001-C`: Eine absichtlich eingeführte Backend-Abweichung wird durch mindestens eine der registrierten D1-, D2- oder D3c-Trajektorienprüfungen fail-closed erkannt. *(untested)*

---

## Closed-loop Regulation

### RQ-REG-002

**Frage:** Verbessert aktive Regulation Stabilität und Recovery eines laufenden SNN unter identischen Ressourcen- oder Sensorperturbationen gegenüber deaktivierter Regulation?

**Status:** in_progress
**Relevanz:** EXP-GEN-0021 validierte Regulationszustände, aber noch keinen funktionalen Closed-loop-Nutzen.

**Aktuelle Antwort:**

> Regulation-on: Druckphase 5, Erholung 25 Spikes; off 15 bzw. 21. Verhältnis 5,0 statt 1,4, bei 20/20 Seeds je Arm identisch. 40 lokale und seedgleiche historische Aggregatfelder-Sätze stimmen überein.

*Konfidenz: low*

**Hypothesen:**
- `H-REG-002-A`: Der registrierte Regulationsfeedbackpfad verbessert die Recovery-Metrik nach einer identischen Druckphase gegenüber Regulation-off. *(untested)*
- `H-REG-002-B`: Koerperbasierte Neuromodulation reduziert Integritaetsverletzungen gegenueber frozen und shuffled Modulation ohne externen Aufgabenscore als Lernsignal. *(untested)*

---

## Computational Scaling

### RQ-CUDA-SCALE-001

**Frage:** Wie verändern sich Laufzeit, Speicherbedarf und numerische Stabilität des CUDA-Backends mit wachsender Netzwerkgröße, Kantenanzahl, Delay-Ring und Simulationsdauer?

**Status:** open
**Relevanz:** Beschleunigung ist nur wissenschaftlich nützlich, wenn Skalierung ohne unbeobachtete Semantik- oder Stabilitätsänderung erfolgt.

**Hypothesen:**
- `H-CUDA-SCALE-001-A`: Oberhalb einer prospektiv zu bestimmenden Crossover-Größe reduziert das CUDA-Backend die Wall-Time pro simuliertem Neuron-Tick gegenüber der CPU-Referenz, ohne die registrierten Paritätsgrenzen zu verletzen. *(untested)*
- `H-CUDA-SCALE-001-B`: Der gemessene GPU-Speicherbedarf lässt sich aus Neuronen-, Kanten-, History- und Delay-Ring-Größen innerhalb einer vorregistrierten Abweichung vorhersagen. *(untested)*

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-BRIAN2GENN-DOCS-2026`: Brian2GeNN development team et al. (2026)

---

## Connectome-Informed Embodiment

### RQ-EMB-002

**Frage:** Welchen messbaren Beitrag leisten korrekte, fehlende, verzoegerte und zeitlich verschobene propriozeptive Rueckmeldungen zur Gelenkregelung?

**Status:** in_progress
**Relevanz:** Temporal shuffle uses a declared offline donor tape, not future online observations.

**Aktuelle Antwort:**

> Über 12 Arme war fehlende Rückkopplung (0,477 rad) und zeitlich gemischtes Feedback (0,478) schlechter als geschlossene Regelung (0,160); die getestete Verzögerung ergab 0,158. Ein Nachteil der konkreten Verzögerung ist hier nicht beobachtet.

*Konfidenz: low*

**Hypothesen:**
- `H-EMB-002-A`: Die mittlere quadratische Zielabweichung ist bei intakter Propriozeption niedriger als bei fehlender oder um 20 Ticks verzoegerter Propriozeption. *(untested)*
- `H-EMB-002-B`: In der festen synthetischen Sechs-Neuronen-Gelenk-Fixture bleiben 50 und 60 Ticks propriozeptive Verzoegerung innerhalb eines vorab definierten Toleranzbands von +0,01 rad mittlerer Tracking-RMSE gegenueber delay_0, waehrend 90 und 100 Ticks die mittlere RMSE um mindestens +0,03 rad erhoehen und delay_0 in mindestens 90 Prozent der gepaarten Seeds den niedrigeren Fehler aufweist. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-EMB-003

**Frage:** Laesst sich eine unbekannte Sensor-Aktor-Zuordnung durch SNN-Plastizitaet erlernen, statt sie im Decoder vorzugeben?

**Status:** open
**Relevanz:** Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.

**Hypothesen:**
- `H-EMB-003-A`: Nach einem unbekannten Aktuatortausch verbessert aktivierte Dreifaktor-Plastizitaet den Holdout-Erfolg gegenueber frozen, random-gateway und shuffled-reward Kontrollen. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-EMB-004

**Frage:** Wie veraendern Aktuatorschwaechung, Blockade und Wiederherstellung die beobachtete SNN-Koerper-Dynamik?

**Status:** in_progress
**Relevanz:** Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.

**Aktuelle Antwort:**

> In 12 Armen erhöhte Aktuatorschwächung (0,365 rad) und Blockade (0,389) den Fehler gegenüber der geschlossenen Regelung (0,160). Wiederherstellung erreichte 0,312 rad: bessere, aber nicht wieder normale Regelgüte.

*Konfidenz: low*

**Hypothesen:**
- `H-EMB-004-A`: Gelenkblockade und Aktuatorschwaechung erzeugen reproduzierbare Unterschiede in Position, Kontakt und sensorischer Aktivitaet gegenueber nominalem Betrieb. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-EMB-007

**Frage:** Verbessert eine Aktionskopie die Vorhersage kommender propriozeptiver Zustaende gegenueber gleich grossen Modellen ohne Aktionsinformation?

**Status:** open
**Relevanz:** Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.

**Hypothesen:**
- `H-EMB-007-A`: Ein trainierter Praediktor mit Aktionskopie erzielt geringeren Holdout-Fehler als no-copy, shuffled-copy und zeitverschobene-copy Kontrollen. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-EMB-008

**Frage:** Generalisiert eine gelernte sensorimotorische Regelung auf zuvor ungesehene Koerperparameter?

**Status:** open
**Relevanz:** Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.

**Hypothesen:**
- `H-EMB-008-A`: Weiterlernen reduziert die Recovery-Zeit nach ungesehener Aenderung von Traegheit, Gelenklaenge oder Aktuatorstaerke gegenueber eingefrorenem Netzwerk bei gleichem Budget. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-CONN-001

**Frage:** Welche veroeffentlichten sensorimotorischen Teilnetzvorhersagen lassen sich mit explizit versioniertem Connectome und Neuronenmodell reproduzieren?

**Status:** open
**Relevanz:** Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.

**Hypothesen:**
- `H-CONN-001-A`: Ein eingefrorener, parametergleicher LIF-Referenzpfad erreicht die vorab deklarierte Uebereinstimmung mit unabhaengigen Feeding/Grooming-Referenzresultaten. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)
- `SRC-CONN-DORKENWALD-2024`: Dorkenwald, S. and others et al. (2024)
- `SRC-CONN-BERG-2026`: Berg, S. and others et al. (2026)

---

### RQ-CONN-002

**Frage:** Welche Strukturmerkmale beeinflussen die sensorimotorische Leistung bei kontrolliert gleicher Netzwerk- und Aufgabengroesse?

**Status:** in_progress
**Relevanz:** Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.

**Aktuelle Antwort:**

> Der strukturierte synthetische 6-Neuronen-Graph (0,160 rad) lag in den 12 Armen vor gradgleicher Umverdrahtung (0,544), Gewichtsmischung (0,383) und Zufallskanten (0,566). Ein Strukturbeitrag ist in diesem begrenzten Regler beobachtet.

*Konfidenz: low*

**Hypothesen:**
- `H-CONN-002-A`: Gezieltes Umverdrahten oder Gewichtsvertauschen veraendert den sensorimotorischen Outcome gegenueber derselben synthetischen Ausgangstopologie bei gleichem Knoten-, Kanten- und Tickbudget. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)
- `SRC-CONN-DORKENWALD-2024`: Dorkenwald, S. and others et al. (2024)
- `SRC-CONN-BERG-2026`: Berg, S. and others et al. (2026)

---

### RQ-EMB-009

**Frage:** Welcher Anteil der beobachteten Koerperleistung stammt vom SNN, vom Decoder oder von einem eigenstaendigen Bewegungscontroller?

**Status:** in_progress
**Relevanz:** No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.

**Aktuelle Antwort:**

> In 12 Armen lagen Closed-loop (0,160 rad), Controller allein (0,199), gemischter Motorpfad (0,340) und getrennter Motorpfad (0,468) auseinander. Der gekoppelte SNN-Pfad trägt in diesem festen Vergleich messbar zur Regelgüte bei.

*Konfidenz: low*

**Hypothesen:**
- `H-EMB-009-A`: Die SNN-abgetrennte Bedingung aendert die Zielabweichung gegenueber SNN-Regelung; ein expliziter PD-Controller wird als separate Leistungsquelle ausgewiesen. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

### RQ-TIME-002

**Frage:** Wie wirken Sensor-/Physik-Abtastzeiten auf den Regelkreis, und bleibt sein Zustand von Ausfuehrungsbatch und UI unabhaengig?

**Status:** in_progress
**Relevanz:** Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.

**Aktuelle Antwort:**

> Über 21 Arme waren 1/16/128-Tick-Batches bei je drei Seeds zustandshash-identisch (RMSE 0,160 rad). Physik 5/15 ms ergab 0,158/0,151; Sensor 5/15 ms 0,160/0,160. Zeitparameter wirken in diesem Aufbau begrenzt.

*Konfidenz: low*

**Hypothesen:**
- `H-TIME-002-A`: Bei fixem neuralem dt=1 ms bleiben kanonische Endzustaende fuer Batchgroessen 1,16,128 identisch; geaenderte Sensor-/Physikraten koennen den Outcome veraendern. *(untested)*

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

---

## Consciousness methodology

### RQ-CNS-101

**Frage:** Welche beobachtbaren Indikatoren unterscheiden konkurrierende Bewusstseinsmodelle, und welche Erlebensbehauptungen bleiben dadurch unidentifiziert?

**Status:** open
**Relevanz:** Theory-to-indicator and identifiability audit; Conceptual/model comparison; no ground-truth phenomenal labels

**Hypothesen:**
- `H-CNS-101-A`: Explizite Theorieannahmen und passende Interventionen reduzieren die Menge beobachtungsvereinbarer Funktionsmodelle; phänomenales Erleben folgt daraus nicht allein. *(untested)*

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-COGITATE`: Cogitate Consortium and others et al. (2025)
- `SRC-CNS-GNWREPLY`: Lionel Naccache et al. (2025)
- `SRC-CNS-SETH`: Anil K. Seth et al. (2025)

---

## Critical methodology

### RQ-EPI-102

**Frage:** Welche Kritikpunkte sind belegt, theorieabhängig, normativ oder rhetorisch, und welche zusätzliche prüfbare Aussage entsteht aus ihrer Bearbeitung?

**Status:** open
**Relevanz:** Argument and critique audit; Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance

**Hypothesen:**
- `H-EPI-102-A`: Eine claimweise Gegenbeispiel- und Quellenprüfung unterscheidet Nachweislücken von unbelegten Erfolgs- oder Unmöglichkeitsbehauptungen. *(untested)*

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

---

## Cross-Backend Learning Semantics

### RQ-LEARN-SEM-001

**Frage:** Welcher versionierte STDP-, STP-, Eligibility-, Reward- und Delay-Vertrag ist notwendig, damit CPU- und CUDA-Lernen ohne stillen Semantikwechsel verglichen werden koennen?

**Status:** in_progress
**Relevanz:** Aktuelle CPU- und CUDA-Pfade besitzen reale Unterschiede bei STP, Credit Window, Weight Decay, Paarparametern und Synapsenidentitaet.

**Aktuelle Antwort:**

> Teilweise bestimmt: vier Lernvertrag-Tests grün; hashgebundener Draft mit Same-Tick-Nullbeitrag und CPU-STDP-Referenzparametern. Für kanonische Vergleiche müssen stabile Kanten-ID, STP, Eligibility/Reward-Credit, Weight Decay und Delay-/Ereignisordnung einheitlich versioniert werden.

*Konfidenz: low*

**Hypothesen:**
- `H-LEARN-SEM-001-A`: Die aktuelle CPU-Referenz erzeugt fuer dieselbe geordnete Spike-/Reward-Sequenz und denselben Checkpointzustand deterministisch dieselben Gewichte, Eligibility-Traces und Pending-Rewards. *(untested)*
- `H-LEARN-SEM-001-B`: Nach Freeze eines gemeinsamen Learning-Vertrags stimmen CPU- und CUDA-Gewichte, Eligibility- und STP-Zustaende innerhalb praeregistrierter Toleranzen ueber denselben Ereignis-/Reward-Verlauf ueberein. *(untested)*
- `H-LEARN-SEM-001-C`: Absichtlich eingefuehrte Abweichungen in Same-Tick-Ordering, Weight Decay, STP oder Reward-Credit-Semantik werden durch den spaeteren kanonischen Learning-Paritaetsvertrag fail-closed erkannt. *(untested)*

**Literatur:**
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

## Cross-Backend Verification Methodology

### RQ-CUDA-PAR-002

**Frage:** Kann ein kanonischer backend-neutraler D1/D2/D3-Paritaetsvertrag mit stabilem Execution Fingerprint spezifizierte Backend-Abweichungen fail-closed erkennen, bevor beschleunigte Ausfuehrungen als wissenschaftlich austauschbar behandelt werden?

**Status:** in_progress
**Relevanz:** Die Frage prueft die Verifikationsmethode selbst und trennt einen technisch konsistenten Paritaetsvertrag von der spaeter separat zu testenden CPU/CUDA-Aequivalenz.

**Aktuelle Antwort:**

> Im geprüften Methoden-Scope ja: 30/30 Backend-Vertragstests grün. Checkpoint bindet Backendversion und Fingerprint; D1/D2-Vergleich erkennt Ereignis-/Zustands- und unvollständige Tick-/Metrikfolgen, D3 prüft Fortsetzung. Nichtserialisierbare Zustände und ungeprüfte Live-Änderungen werden abgewiesen.

*Konfidenz: low*

**Hypothesen:**
- `H-CUDA-PAR-002-A`: Bei identischer kanonischer Konfiguration, Seed-, Backend-, Versions- und Tick-Spezifikation ist der Execution Fingerprint deterministisch und unabhaengig von Mapping-Einfuegereihenfolge; mindestens eine geaenderte spezifizierte Identitaetskomponente erzeugt einen anderen Fingerprint. *(untested)*
- `H-CUDA-PAR-002-B`: Fuer die registrierte Fehlerklasse werden leere Evidenz, NaN/Inf-Zustaende, Spike-Ereignisabweichungen und kausale D3-Trajektorienabweichungen durch den kanonischen Paritaetsvertrag fail-closed erkannt. *(untested)*

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## Determinism

### RQ-DET-001

**Frage:** Bleibt die Spikefolge bei gleichem Seed, Input und Zustand deterministisch?

**Status:** in_progress
**Relevanz:** Determinismus ist Voraussetzung für kausale Analyse und reproduzierbare Forschung.

**Aktuelle Antwort:**

> Im geprüften CPU-Scope ja: V83 reproduzierte in 20/20 Seed-Paaren alle Spike- und Endzustandshashes über insgesamt 40.000 native Schritte. V80b stellte 12/12 Restore-Paare exakt wieder her. Technische Reproduzierbarkeit, keine allgemeine Laufzeit- oder CUDA-Garantie.

*Konfidenz: medium*

**Hypothesen:**
- `H-SNN-003-A`: Bei gleichem Seed, Input und Anfangszustand sind Spike-Abfolgen deterministisch identisch. *(supported)* — Evidenz: EVID-2026-01, EVID-2026-03, EVID-2026-05, EVID-2026-07, EVID-2026-09, EVID-2026-11, EVID-2026-13, EVID-2026-15

**Claims:**
- `CLAIM-DET-001`: Brain-5D erzeugt bei identischem Seed, Input und Anfangszustand deterministisch identische Spike-Abfolgen und Netzwerkzustände. *(inconclusive, low)* — Evidenz: EVID-2026-01, EVID-2026-03, EVID-2026-05, EVID-2026-07, EVID-2026-09, EVID-2026-11, EVID-2026-13, EVID-2026-15

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

**Evidenzen:** EVID-2026-01, EVID-2026-03, EVID-2026-05, EVID-2026-07, EVID-2026-09, EVID-2026-11, EVID-2026-13, EVID-2026-15

---

## Deterministic Accelerated Execution

### RQ-CUDA-DET-001

**Frage:** Unter welchen eingefrorenen Ausführungsbedingungen kann ein CUDA-Backend dieselbe Determinismusklasse wie die CPU-Referenz erreichen?

**Status:** in_progress
**Relevanz:** GPU-Beschleunigung darf wissenschaftliche Reproduzierbarkeit nicht implizit verändern; Seed-, RNG-, Scheduling- und Zustandsverträge müssen deshalb explizit prüfbar sein.

**Aktuelle Antwort:**

> Ein begrenzter technischer Teilvertrag ist nachgewiesen: feste Graphen, eingefrorene Eingaben und explizite binary64-/Integer-Tags einschließlich Signed Zero lieferten auf CPU/RTX3060 in 500 Graphläufen und 1000 isolierten G_ADD-Aufrufen exakt gleiche Vergleichswerte. Ein unvollständiger früherer CUDA-Determinismusversuch bleibt offen; daraus folgt keine volle native SNN-Determinismusklasse.

*Konfidenz: low*

**Hypothesen:**
- `H-CUDA-DET-001-A`: Bei identischem Source Freeze, Execution-Fingerprint, Seed, Input und Anfangszustand erzeugt derselbe CUDA-Vertrag in Wiederholungsläufen exakt dieselbe Spike-Ereignisfolge. *(untested)*
- `H-CUDA-DET-001-B`: Ein spezifizierter Counter-RNG erzeugt für dieselben Schlüsselwerte reproduzierbare stochastische Entscheidungen unabhängig von Thread-Scheduling und Warp-Timing. *(untested)*
- `H-CUDA-DET-001-C`: Änderungen von Blockgröße oder Schedule, die laut eingefrorenem Vertrag keine arithmetische Semantik ändern dürfen, verändern die registrierte D1-Ereignissignatur nicht. *(untested)*

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## Digital Gateway Integrity

### RQ-MSBA-E04

**Frage:** Bleibt digitale Payload-Integritaet unter Ressourcen-Drosselung exakt erhalten, waehrend lediglich Durchsatz und Admission sinken?

**Status:** in_progress
**Relevanz:** Sichert die wissenschaftliche und technische Trennung zwischen lernbarer Weiterleitung und unveraenderlicher digitaler Nutzlast.

**Aktuelle Antwort:**

> In der synthetischen digitalen Referenz bleiben 450 zugelassene Prüfsummen exakt: gedrosselt und Replay je 129/192 zugelassen, ungedrosselt 192/192. Alle Eingabe-Hashwerte unabhängig aus Seed/Fixture-Bytes rekonstruiert, alle gespeicherten Ein-/Ausgabe-/Serialisierungs-Hashes identisch.

*Konfidenz: low*

**Hypothesen:**
- `H-MSBA-E04-A`: Ressourcen-Drosselung reduziert die zugelassene Symbolrate, erzeugt aber keine Mutation der digitalen Payload oder ihrer Checksumme. *(untested)*

---

## Digital Neural Interface Codec and Binding

### RQ-GW-CODEC-001

**Frage:** Kann ein explizit deklarierter neuronaler Codec strukturierte digitale Information unter kontrolliertem Ressourcenbudget so abbilden, dass relevante Werte und Relationen im SNN nutzbar und im Readout wieder unterscheidbar bleiben?

**Status:** open
**Relevanz:** Trennt die bloße Erreichbarkeit digitaler Daten von einer testbaren neuronalen Repräsentations- und Binding-Leistung. Der optionale 100x100-Populationsraum ist nur ein Kandidat und kein vorweggenommener Semantik-Claim.

**Hypothesen:**
- `H-GW-CODEC-001-A`: Ein vorab deklarierter strukturierter neuronaler Codec erhaelt unter einem gematchten Ressourcenbudget die fuer die Zielaufgabe notwendigen Wert- und Relationsbindungen besser als eine informationzerstoerte beziehungsweise nicht-lokalitaetserhaltende Kontrollkodierung. *(untested)*

---

## Embodied causality

### RQ-CNS-113

**Frage:** Liefert geschlossene Sensor-Aktor-Kopplung einen Zusatznutzen gegenüber identischem offenem oder yoked Feedback?

**Status:** open
**Relevanz:** Closed-loop versus open-loop/yoked replay; No necessity/sufficiency claim for consciousness; no real hardware deprivation

**Hypothesen:**
- `H-CNS-113-A`: Geschlossene Rückkopplung verbessert sichere Anpassung an neue Störungen gegenüber ressourcengematchtem Replay. *(untested)*

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-SETH`: Anil K. Seth et al. (2025)

---

## Embodiment

### RQ-EMB-001

**Frage:** Kann Brain-5D in einer Sensor-Aktor-Schleife (Embodiment) sinnvoll agieren?

**Status:** in_progress
**Relevanz:** Embodiment erweitert Brain-5D von einer reinen Simulation zu einem interaktiven System.

**Aktuelle Antwort:**

> Die feste synthetische 6-Neuronen-Regelung zeigte über 3 Seeds × 3 Bedingungen einen geringeren mittleren Gelenkfehler mit geschlossener Rückkopplung (0,160 rad) als mit aufgezeichnetem Yoked-Replay (0,359) oder ohne Feedback (0,477).

*Konfidenz: low*

**Hypothesen:**
- `H-EMB-001-A`: Brain-5D kann in einer geschlossenen Sensor-Aktor-Schleife zielgerichtet agieren. *(untested)*
- `H-EMB-001-B`: Unter einer identischen externen Stoerung unterscheiden sich tracking_rmse_rad und Sensorkonsequenzen zwischen geschlossenem Kreis, yoked Replay und unterbrochener Rueckmeldung. *(untested)*

---

## Empirical Evaluation

### RQ-EVAL-001

**Frage:** Do dimension-guided 2D/3D/4D/5D/6D/8D graphs differ in output spike propagation under matched graph budgets?

**Status:** in_progress
**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Aktuelle Antwort:**

> Bei 128 Neuronen/1.024 Synapsen erneut 130/130 gültige Läufe mit 33.280 Ticks auf sauberem Quellstand. 10/10 identische Graphgruppen zeigen identische Zustands- und Spike-Hashes über sechs Geometrielabel. Ausgabe-Spikes pro Geometrie 2D/3D/4D/5D/6D/8D: 71,7/80/74,8/77/76,2/74,2; Zufall 69,6. 8D schneller als 5D (4,0 vs 4,5 Ticks).

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-001-A`: The 5D-guided connectivity yields different output spike counts from at least one non-5D geometry; no optimal-dimension claim. *(untested)*

---

### RQ-EVAL-002

**Frage:** Does native reward/eligibility acquisition improve teacher-free frozen novel association probes against four matched controls?

**Status:** in_progress
**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Aktuelle Antwort:**

> Vorläufig positive begrenzte DATA-Antwort: Der isolierte CLI-Rerun vollendete 50/50 Arme auf zehn Seeds; Lernen 314/400 (78,5 %) versus je 200/400 (50 %) ohne Lernen, Sham, Gewichtsreset und Gewichts-Shuffle. Holm-p 0,0078125; alle Seeds verbesserten sich.

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-002-A`: Learning-on has higher paired seed-level test accuracy than off, sham, reset and weight-shuffled controls on the declared synthetic task. *(untested)*

---

### RQ-EVAL-003

**Frage:** Does native single-cell split-Euler dynamics agree with Brian2 under identical updates, currents and disabled adaptation?

**Status:** in_progress
**Relevanz:** Historical free-running comparison retained as a scientific negative; its long-horizon exact-trajectory criterion is not reused as a local transition-equivalence claim.

**Aktuelle Antwort:**

> Nein im historischen freien 1000-Tick-V1-Protokoll: alle drei isolierten CLI-Wiederholungen reproduzieren max. v-Abweichung 99,5811 und u-Abweichung 13,9960; je ein zusätzlicher nativer Spike gegenüber Brian2. Die exakten freien Trajektorien sind nicht konform.

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-003-A`: Spike events agree exactly and maximum absolute v/u discrepancy is at most 1e-8 for every tested seed in the historical 1000-tick free-running comparison. *(untested)*

---

### RQ-EVAL-004

**Frage:** What throughput and sampled process memory arise in short active four-outgoing-edge workloads through 100000 neurons?

**Status:** in_progress
**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Aktuelle Antwort:**

> Deskriptiv auf Thomas-PC: 15/15 endliche 32-Tick-Arme, je vier Ausgangskanten. Median Ticks/s bei 128/1.024/5.000/25.000/100.000 Neuronen: 3455/480/91,28/15,72/2,93. Bei 100.000/400.000 Synapsen 729–730 MiB gemessene Prozess-RSS nach Lauf. 480/480 historische Spikeanzahlfelder gleich.

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-004-A`: All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim. *(untested)*

---

### RQ-EVAL-005

**Frage:** Does corrected canonical base256 addressing execute the declared active-scaling workload through100000 neurons without changing graph budgets?

**Status:** in_progress
**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Aktuelle Antwort:**

> Ja als gemessener Engineering-Teilbefund: korrigierte base256-Adressierung führt 15/15 finite 32-Tick-Arme 128–100.000 Neuronen mit exakt vier Kanten/Neuron aus; 100.000/400.000 Synapsen Median 3,06 Ticks/s, 728–731 MiB Prozess-RSS. 479/480 historische Spikeanzahlfelder und 15/15 Ereignissummen gleich; die eine Abweichung bleibt offen.

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-005-A`: All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim. *(untested)*

---

## Epistemology

### RQ-EPIST-001

**Frage:** Was gilt als Erkenntnis des Systems Brain-5D im Unterschied zur Erkenntnis des Forschers?

**Status:** open
**Relevanz:** Epistemologische Grundlagen für maschinelle Wissensproduktion.

**Hypothesen:**
- `H-EPIST-001-A`: Systemerkenntnis und Forschererkenntnis sind in Brain-5D kategorial unterscheidbar. *(untested)*

---

### RQ-EPIST-002

**Frage:** Unter welchen Bedingungen reduziert eine explizite Trennung von Quelle, Entscheidung, Ausfuehrung, DATA, Review, EVID und Claim epistemische Fehlklassifikationen in schnell iterierender, KI-assistierter MHRN-Forschung?

**Status:** in_progress
**Relevanz:** Macht die epistemologisch-methodische Achse selbst prospektiv pruefbar, statt Prozessverbesserung aus einzelnen Korrekturereignissen abzuleiten.

**Aktuelle Antwort:**

> Ein technischer und deskriptiver Zwischenbefund: Quellen-, Review- und Freeze-Kontrollen weisen ungültige oder nicht autorisierte Freigaben ab. Am 02.01. bleiben 19 historische EVID unverändert, EVID17 zurückgezogen und elf neue Kandidaten getrennt.

*Konfidenz: low*

**Hypothesen:**
- `H-EPIST-002-A`: Reviewer mit einem status- und provenienzgetrennten Claim-Paket weisen gegenueber einem inhaltlich aequivalenten abgeflachten Summary-Paket eine geringere Rate vorab definierter epistemischer Klassifikationsfehler auf. *(untested)*

---

## Ethics

### RQ-ETH-001

**Frage:** Wie verteilen sich epistemische Beiträge, Entscheidungsmacht, formale Autorenschaft und wissenschaftliche Verantwortung bei Human–AI-gestützter MHRN-Forschung?

**Status:** open
**Relevanz:** Trennt Beitragsprovenienz, Generierung, Kanonisierung, formale Autorenschaft und Verantwortung, statt maschinelle Beteiligung mit Autorenschaft gleichzusetzen.

**Hypothesen:**
- `H-ETH-001-A`: Die Autorenschaft von Brain-5D-Erkenntnissen ist ein verteiltes Phänomen zwischen Mensch, Modell und System. *(untested)*
- `H-ETH-001-B`: Vollständige Provenienzketten erlauben unabhängigen Kodierern, materielle epistemische Beiträge von Mensch, Modell und Software reproduzierbar definierten Rollen zuzuordnen. *(untested)*
- `H-ETH-001-C`: Kanonisierung ist eine von der bloßen Generierung trennbare epistemische Handlung und lässt sich in MHRN-Claim-Episoden als Auswahl-, Prüf- oder Freigabeentscheidung identifizieren. *(untested)*
- `H-ETH-001-D`: Unter gegenwärtigen Forschungsintegritäts- und Publikationsstandards verbleiben formale wissenschaftliche Autorenschaft und Verantwortung bei verantwortlichen natürlichen Personen, auch wenn KI-Systeme materiell beitragen. *(untested)*
- `H-ETH-001-E`: Eine mehrdimensionale Beitrags- und Verantwortungsmatrix erhöht bei denselben Claim-Episoden die Audit-Vollständigkeit gegenüber einer binären Autor-Werkzeug-Klassifikation, ohne die Reproduzierbarkeit der Kodierung zu verschlechtern. *(untested)*

---

### RQ-ETH-002

**Frage:** Wo liegt die Kontrolle und Verantwortung bei Brain-5D-Experimenten?

**Status:** open
**Relevanz:** Verantwortungsverteilung zwischen Entwickler, Modell und automatisiertem System.

**Hypothesen:**
- `H-ETH-002-A`: Die Kontrolle über Brain-5D-Experimente liegt primär beim Entwickler, nicht beim automatisierten System. *(untested)*

---

## Evidence governance

### RQ-EPI-101

**Frage:** Verhindert eine getrennte Kandidaten-, Review- und Replikationskette zirkuläre Evidenzfreigabe?

**Status:** in_progress
**Relevanz:** Evidence lineage and external-replication audit; A completeness check cannot authenticate external people or establish the underlying scientific claim

**Aktuelle Antwort:**

> Die Trennung funktioniert für geprüfte technische Schranken: Kandidaten können sich nicht selbst akzeptieren; fehlerhafte Quellenbindung, fehlendes Review oder manipulierte öffentliche Metadaten werden abgewiesen. Externe Replikation bleibt ausdrücklich offen.

*Konfidenz: low*

**Hypothesen:**
- `H-EPI-101-A`: Duplizierte oder umetikettierte Artefakte und selbstbehauptete externe Reviews werden nicht als unabhängige Bestätigung akzeptiert. *(untested)*

**Literatur:**
- `SRC-CNS-COGITATE`: Cogitate Consortium and others et al. (2025)

---

## Executable Semantics

### RQ-GATE-IR-001

**Frage:** Kann die Gate-IR als backendunabhängiger ausführbarer Semantikvertrag für die unterstützten MHRN-Gate-Operationen dienen?

**Status:** in_progress
**Relevanz:** Eine explizite Zwischenrepräsentation könnte Python-Referenz, PTX-Lowering und spätere Backends gegen denselben Vertrag prüfbar machen.

**Aktuelle Antwort:**

> Ja im eng geprüften Gate-IR-Referenzumfang: physische RTX 3060, G_ADD binary64 1000/1000; fünf aktuelle Graphen mit 14/44/110/149/181 Gattern je 100 Läufe × 12 Ticks, 597.600 numerische Signalwerte und ebenso viele Typ-Tags exakt CPU/GPU-gleich (0 Abweichungen). Gemeinsames Typ- und Signed-zero-Semantikformat ist entscheidend.

*Konfidenz: low*

**Hypothesen:**
- `H-GATE-IR-001-A`: Jeder im Studienumfang unterstützte Gate-Typ besitzt einen deterministischen Referenzoperator mit festgelegter Eingabe-, Ausgabe- und Fehlersemantik. *(untested)*
- `H-GATE-IR-001-B`: Referenzinterpreter und PTX-Lowering erzeugen für denselben gültigen Gate-Graph innerhalb der präregistrierten numerischen Toleranz äquivalente Ausgaben. *(untested)*
- `H-GATE-IR-001-C`: Für die spezifizierte Fehlerklasse werden ungültige Gate-IR-/ABI-Konfigurationen vor Kernel-Ausführung fail-closed abgelehnt. *(untested)*

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## Executive control

### RQ-CNS-111

**Frage:** Kann das System Regeln umkehren und begonnene Reaktionen auf Stoppsignale unterbrechen, ohne Ausgaben nur zu unterdrücken?

**Status:** open
**Relevanz:** Separate go/no-go, rule reversal and stop-signal substudies; No pooled score across substudies; cognitive stopping is not safety emergency stopping

**Hypothesen:**
- `H-CNS-111-A`: Auf getrennten Aufgaben überstehen Reversal-Anpassung und Stoppleistung motorische sowie Zufallskontrollen. *(untested)*

**Literatur:**
- `SRC-CNS-STOP`: Frederick Verbruggen and others et al. (2019)
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

---

## Frozen Environment Verification

### RQ-FE-001

**Frage:** Kann ein versionierter Frozen-Environment-Vertrag Manifestintegritaet, wiederholbaren Replay und kausale D3-Trajektorienpruefung fail-closed bereitstellen, ohne Engineering-Verifikation mit wissenschaftlicher Evidenz zu verwechseln?

**Status:** in_progress
**Relevanz:** CPU/CUDA-D3-Paritaet ist nur interpretierbar, wenn Umweltzustand, Sensorfolge, Reward-Semantik, RNG-Provenienz und Episodegrenzen explizit eingefroren und reproduzierbar sind.

**Aktuelle Antwort:**

> Ja für den geprüften Engineering-Vertrag: sechs FE-Vertrags- und 13 Backendadapter-Tests bestanden. Versioniertes Manifest, geordnete Boundary-Frames, expliziter Weltzustand, RNG, Reward und Episodenregeln ermöglichen CPU-Self-Replay; fehlende Rewards und ungültige Frames werden abgewiesen.

*Konfidenz: low*

**Hypothesen:**
- `H-FE-001-A`: Zwei Builds aus identischen kanonischen Frozen-Environment-Eingaben erzeugen dasselbe Manifest-Artefakt und denselben Manifest-SHA256; jede claim-relevante Artefaktmanipulation wird fail-closed erkannt. *(untested)*
- `H-FE-001-B`: Zehn Wiederholungen desselben FE-2-Vertrags mit identischem Anfangszustand, RNG-Vertrag und deterministischer Aktionspolicy erzeugen bit-identische kanonische Trajektorien-Digests. *(untested)*
- `H-FE-001-C`: Der kanonische D3c-Paritaetsvergleich akzeptiert identische FE-3-Trajektorien und erkennt absichtliche Action-, Reward-, State-, Manifest- oder RNG-Abweichungen fail-closed. *(untested)*

---

## Fuzzy LUT benchmarks

### RQ-FLUT-008

**Frage:** What feedback signals make negative credit causally useful?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: explicit teacher, environment reward, prediction-error proxy, positive-only, no-feedback, confirmed omission, shuffled reward; signed eligibility and reversal. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT003 Umkehr negativ. FLUT004 reversible Hysterese: 72/72 neue Wahrheit exakt nach partieller Umkehr, alle 72 Stoerungs-Retentionen bestanden (5 richtige, 1 gekippte, 2 fehlende Rueckmeldungen pro Paar). Signed-credit-Gate allein Phase 3 nur 36/72 exakt.

*Konfidenz: low*

**Literatur:**
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

---

### RQ-FLUT-009

**Frage:** How far can reward reach across levels and delays?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: 1/5/20/50/100/200 logical ticks; matched reward schedule, local eligibility, explicit causal routing, TD/lambda adapter; old A→X reversal to A→Y with unrelated B→Z retained. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT003 Credit lokal exakt, Umkehr negativ. FLUT004 logische Delays 1/5/20/50/100/200: 72/72 exakte partielle Umkehr, bei 201 12/12 Ablaufkontrollen. Alle 124.992 Episodenzustaende, lokale Eligibility und Raw-IDs exakt unabhaengig rekonstruiert.

*Konfidenz: low*

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-RAO-BALLARD-1999`: Rajesh P. N. Rao et al. (1999)

---

### RQ-FLUT-010

**Frage:** Which coactivations represent binding rather than background coincidence?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: true pair controls, independent frequency-matched distractors, shuffled timing, frequency-only, relevance-weighted, sparse attention; false bind rate, precision/recall, category growth. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT004 gleichhaeufige Paare: Hysterese Phase 1/2/3 je 72/72 exakte Wahrheitsmenge; historisches positives Credit Phase 1 72/72, Phase 2 0/72. Frequenz und Shuffle Phase 2 0/72 exakt. Reversible Bindungsselektion belegt innerhalb vorgegebener Referenz.

*Konfidenz: low*

**Literatur:**
- `SRC-SYNCHRONY-1989`: Charles M. Gray et al. (1989)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

### RQ-FLUT-011

**Frage:** Does adaptive novelty improve acquisition under controlled memory budgets?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: fixed versus resource-adaptive threshold/radius, identical data, no holdout tuning; fragmentation, false merge, retention, capacity. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)

---

### RQ-FLUT-012

**Frage:** Can inactive prototypes and references be retired without losing observations or leaving invalid pointers?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: append-only journal, stable ID tombstones, reference audit, replay, reclamation with reachability and no ID reuse. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Teilweise technisch: Tombstone-Retirement wurde mit negativer Rückmeldung geprüft. Die betroffene Kategorie bleibt identifizierbar, ist nicht mehr aktiv, Recall wird unbekannt; abhängige promotete Coactivation verschwindet aus aktiver Auswahl. Alle fünf Roh-Episoden bleiben archiviert.

*Konfidenz: low*

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)

---

### RQ-FLUT-013

**Frage:** How do sparse binding/candidate budgets affect cost and quality?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: full vs bounded active-set, spatial adjacency, temporal persistence, observed connectivity; candidate counts, memory, wall time, false binding. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

### RQ-FLUT-014

**Frage:** Does the hybrid architecture beat matched simple and external baselines on a bounded task?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: matched capacity, optimization budget, dataset, splits, metric; report uncertainty and negative results. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)

---

## Fuzzy LUT hierarchy

### RQ-FLUT-001

**Frage:** Does analog graded recall improve interpolation and calibrated abstention over binary and exact analog tables?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched teacher, same holdout; MAE, coverage, calibration and false activation. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT001: 216 Referenzarme, 41.472 Abfragen. Analog MAE 75,61/65535, gegenüber binär 21.330,47, nearest 1.533,09; nahezu identisch linear. Alle drei Vergleichsschätzungen inkl. exact Holm-p=0,000732; aber 100 % Falschakzeptanz nahe außerhalb. Gesamtkriterien gescheitert.

*Konfidenz: low*

**Literatur:**
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)
- `SRC-SELECTIVE-2017`: Yonatan Geifman et al. (2017)

---

### RQ-FLUT-002

**Frage:** How do novelty threshold, distance, center update and radius adaptation affect stability/plasticity?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: centroid vs EMA, Manhattan/Chebyshev/RMS, fixed adaptive radius; category count, interference, retention. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT002: 288 CPU-Referenzarme, 12 Seeds × 24 Varianten. Adaptive Reward-Radien vs feste Radien: neue Genauigkeit -12,45 Prozentpunkte, alte -3,06; weniger Kategorien (16,92 vs 22,67), mehr gemischte (4,00 vs 1,26). Primärkriterien nicht erfüllt (einseitig p=1).

*Konfidenz: low*

**Literatur:**
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)

---

### RQ-FLUT-003

**Frage:** Can raw-first recurrence-based promotion produce reusable higher representations without copying raw vectors?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: promotion off, fixed categories, thresholds; unique IDs, references, storage bytes and recurrence. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Teilweise im CPU-Referenzmodell: 8/8 Hierarchie- und 8/8 Konfigurationsfixtures grün. Drei getrennte Beobachtungsepisoden erzeugen ohne vorbereitete Prototypen eine Kategorie und Promotion; Rohjournal geht Verarbeitung voraus, ein blockierter Eintrag kann später ohne zweite Journalzeile verarbeitet werden.

*Konfidenz: low*

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)

---

### RQ-FLUT-004

**Frage:** Can simultaneous coactivation and ordered temporal composition emerge without preset features and generalize to held-out combinations?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: coactivation/sequence off, shuffled timing, reordered sequences; held-out prediction prior to adaptation and after acquisition separately. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Im CPU-Referenzcode technisch möglich: gleichzeitige Coactivation und geordnete Sequenz sind getrennte Bindungen. Wiederholung desselben Ereignisses innerhalb einer Episode reicht nicht; über verschiedene Episoden entstehen Promotionen. Umgekehrte Reihenfolge ist nicht automatisch bekannt.

*Konfidenz: low*

**Literatur:**
- `SRC-SYNCHRONY-1989`: Charles M. Gray et al. (1989)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

### RQ-FLUT-005

**Frage:** Can explicitly negative credit, true-negative evidence, local inhibition and anti-Hebbian feedback improve boundaries without suppressing valid learning?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: positive-only, signed, inhibition disabled, confirmed omission vs unknown, time-shuffled rewards; TP/TN/FP/FN, credit locality, reversal and forgetting. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> FLUT003: alle 72 Umkehrkriterien negativ. FLUT004: reversible signierte Netto-Episodenzahl erreicht in 72/72 gueltigen Faellen exakt neue und alte relevante Bindungen bei partieller Umkehr; alle 12 Ablaufkontrollen bestanden. Negative Ruckmeldung kann Promotion rueckgaengig machen.

*Konfidenz: low*

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

### RQ-FLUT-006

**Frage:** Can far-out-of-support inputs be acquired through First Area without treating novelty storage as successful extrapolation?

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: zero/unknown outputs, no update at holdout; novelty rate, recovery, transfer, storage pressure. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Technisch kann Novelty neue Kategorien erzeugen, ohne unbekannt mit Null gleichzusetzen. FLUT001: bei 216 Referenzarmen nah außerhalb der gelernten Anker 100 % fälschlich akzeptiert, außerhalb Radius 0 %. Externe Ankerhüllengrenze verhinderte nahe und ferne Falschakzeptanz, ohne Interpolation zu ändern.

*Konfidenz: low*

**Literatur:**
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-SELECTIVE-2017`: Yonatan Geifman et al. (2017)

---

### RQ-FLUT-007

**Frage:** Can config-selected strategies retain parity under repeated CPU/CUDA runs, checkpoint/replay and resource escalation?

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched integer semantics, timing and queues; exact digest, lost events, memory, latency/utilization. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## Gateway Learning

### RQ-GW-001

**Frage:** Verbessert strukturierte Gateway-Plastizitaet das Lernen gegenueber Frozen-, Random- und Shuffle-Kontrollen?

**Status:** open
**Relevanz:** Direkter Vergleich der experiment-only Gateway-Bedingungen.

**Hypothesen:**
- `H-GW-001-A`: Strukturierte experimentelle Gateway-Plastizitaet verbessert eine vorab definierte Lernmetrik gegenueber Frozen-, Random- und Shuffle-Kontrollen. *(untested)*

---

## Gateway Resources

### RQ-GW-007

**Frage:** Wie skalieren Gateway-Latenz, Traffic, synaptische Operationen und Energie unter wachsender Topologie?

**Status:** open
**Relevanz:** Operationalisiert Bandbreiten- und Ressourcenlimits fuer spaetere Promotion-Gates.

**Hypothesen:**
- `H-GW-007-A`: Gateway-Traffic, Latenz und Energie skalieren innerhalb definierter Limits nachvollziehbar mit der aggregierten Topologie. *(untested)*

---

## Gateway Stability

### RQ-GW-003

**Frage:** Fuehrt Gateway-Plastizitaet zu einer Destabilisierung des Core-Netzes?

**Status:** open
**Relevanz:** Prueft Stabilitaet, Limits, Latenz und Ressourcenverbrauch getrennt vom Lernnutzen.

**Hypothesen:**
- `H-GW-003-A`: Ein gebundener Gateway-Lernpfad verletzt unter den definierten Limits keine vorab festgelegte Core-Stabilitaetsgrenze. *(untested)*

---

## Gateway Structure

### RQ-GW-005

**Frage:** Entstehen unter identischen Seeds reproduzierbare Strukturmuster im Gateway?

**Status:** open
**Relevanz:** Prueft Strukturveraenderungen mit deterministischem Journal und Seed-weiser Replikation.

**Hypothesen:**
- `H-GW-005-A`: Strukturveraenderungen zeigen unter identischen Seeds eine reproduzierbare Verteilung, die von Shuffle- und Random-Kontrollen unterscheidbar ist. *(untested)*

---

## Gateway Transfer and Interference

### RQ-GW-004

**Frage:** Generalisiert ein gelerntes Gateway auf neue Inputs, ohne erworbene Faehigkeiten zu stoeren?

**Status:** open
**Relevanz:** Verbindet Transfer- und Interferenzkontrollen in einem getrennten Evaluationsfenster.

**Hypothesen:**
- `H-GW-004-A`: Ein gelerntes Gateway erhaelt Holdout-Leistung und verursacht keine vorab definierte Interferenzregression. *(untested)*

---

## Generalization

### RQ-CNS-116

**Frage:** Überträgt das System gelernte Regeln auf strikt zurückgehaltene Aufgabenfamilien ohne externen Informationszugang?

**Status:** open
**Relevanz:** ARC-inspired held-out compositional transfer; A new adaptation is not an official ARC leaderboard score or consciousness test

**Hypothesen:**
- `H-CNS-116-A`: Ein vorab eingefrorener Lernprozess übertrifft budgetgematchte Baselines auf unveröffentlichten Transformationsfamilien. *(untested)*

**Literatur:**
- `SRC-CNS-ARC`: Francois Chollet et al. (2019)

---

## Geometry and scaling

### RQ-CNS-117

**Frage:** Verbessert wirksame 5D-Geometrie eine definierte Leistung gegenüber 2D bis 6D und nichtgeometrischen Kontrollen bei gematchten Budgets?

**Status:** open
**Relevanz:** Matched dimensionality and null-geometry comparison; No neuron-count consciousness threshold; current native N-D adapter must be audited before execution

**Hypothesen:**
- `H-CNS-117-A`: Der vorab festgelegte 5D-Kontrast besitzt einen robusten Aufgabenmehrwert, der reine Umadressierungs-, Dichte- und Budgeteffekte übersteht. *(untested)*

**Literatur:**
- `SRC-CNS-LSNN`: Guillaume Bellec and others et al. (2018)
- `SRC-CNS-NEURONS`: Frederico A. C. Azevedo and others et al. (2009)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

---

## Governed Structural Plasticity

### RQ-STRUCT-APPROVAL-001

**Frage:** Kann ein versionierter Approval- und Host-Barrieren-Vertrag strukturelle Mutation fail-closed autorisieren, ohne Safety-, Journal-, Identitaets- oder wissenschaftliche Freeze-Grenzen zu umgehen?

**Status:** in_progress
**Relevanz:** Growth, Pruning und Apoptose duerfen nicht allein aus einer Policy-Empfehlung oder GPU-Verfuegbarkeit Mutationserlaubnis ableiten.

**Aktuelle Antwort:**

> Im Descriptor-Engineering ja: 35/35 Approval-Tests bestanden. Policyhash bindet Felder und Modus; manuelle Freigabe bzw. eingefrorene Preregistrierung sind explizite Voraussetzungen. Fehlende Topologieerlaubnis, Barriere, Journalgesundheit oder Freeze-Erlaubnis blockieren den getesteten Mutationsvertrag.

*Konfidenz: low*

**Hypothesen:**
- `H-STRUCT-APPROVAL-001-A`: Jeder Mutationsversuch ohne modus-spezifische Autorisierung, verfuegbare Structural Barrier, gesundes Journal und erlaubenden Scientific Freeze wird fail-closed abgelehnt. *(untested)*
- `H-STRUCT-APPROVAL-001-B`: Der Policy-Artifact-Hash ist bei identischem Vertrag, Modus und Config deterministisch und aendert sich bei einer relevanten Policy- oder Modusaenderung. *(untested)*

---

## Hierarchical regularity

### RQ-CNS-104

**Frage:** Unterscheidet das System lokale von globalen Regelverletzungen über mehrere Sequenzen?

**Status:** open
**Relevanz:** Local-global auditory analogue; Human paradigm adaptation, not a clinical consciousness diagnosis

**Hypothesen:**
- `H-CNS-104-A`: Eine globale Regelverletzungsantwort übersteht Kontrolle der letzten Reizidentität und lokaler Häufigkeit sowie eine selektive Langzeitpfad-Ablation. *(untested)*

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

---

## Homeostasis

### RQ-HOM-001

**Frage:** Kann synaptische Homeostase die Feuerrate in einem SNN stabilisieren?

**Status:** in_progress
**Relevanz:** Homeostase ist ein zentraler biologischer Regulationsmechanismus.

**Aktuelle Antwort:**

> Drei native CPU-Versuche (20 Hz): HOM001 32 Zellen -76,62/60,89 %, HOM002 128 -74,83/59,86 %, HOM003 128 rekurrent -73,00/58,91 % Zielfehler vs fixed/yoked. V10 beobachtete Spikes und Gain ausstehender nativer Ereignisse: XOR 1.728/1.728 ohne Replay innerhalb der Episode.

*Konfidenz: low*

**Hypothesen:**
- `H-HOM-001-A`: Synaptische Homeostase hält die mittlere Feuerrate eines SNN innerhalb eines definierten Sollbereichs. *(untested)*

**Literatur:**
- `SRC-TURRIGIANO-2008`: Gina G. Turrigiano et al. (2008)

---

### RQ-HOM-002

**Frage:** Wie interagiert Homeostase mit STDP? Wirken sie synergistisch oder antagonistisch?

**Status:** in_progress
**Relevanz:** Das Zusammenspiel beider Mechanismen ist entscheidend für stabile Plastizität.

**Aktuelle Antwort:**

> V78b bestätigt die behauptete Synergie von STDP und Homeostase nicht: nach Korrektur der unwirksamen Schwellwertmanipulation in V78 wurden 96 gültige Arme mit 288.000 nativen Schritten ausgewertet; der Synergie-Endpunkt blieb negativ.

*Konfidenz: low*

**Hypothesen:**
- `H-HOM-002-A`: Homeostase und STDP wirken synergistisch: Homeostase verhindert STDP-induzierte Drift. *(untested)*

**Literatur:**
- `SRC-TURRIGIANO-2008`: Gina G. Turrigiano et al. (2008)

---

## Identity law and moral status

### RQ-WEL-103

**Frage:** Wie sind Pause, Reset, Löschen, Kopieren und Experimentieren bei hypothetischer Empfindungsfähigkeit rechtlich und moralisch zu unterscheiden?

**Status:** open
**Relevanz:** Normative/legal argument and continuity audit; No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder

**Hypothesen:**
- `H-WEL-103-A`: Technische Zustandsgleichheit allein entscheidet weder subjektive Identität noch moralische Zulässigkeit; geltendes Recht und hypothetische Reform sind getrennt begründbar. *(untested)*

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)
- `SRC-CNS-LAW211`: Bundesrepublik Deutschland et al. (2026)
- `SRC-CNS-LAW212`: Bundesrepublik Deutschland et al. (2026)
- `SRC-CNS-LAW103`: Bundesrepublik Deutschland et al. (2026)

---

## Language Organ

### RQ-LLM-001

**Frage:** Kann ein Language Organ (SNM ↔ LLM) sinnvolle Kommunikation ermöglichen?

**Status:** open
**Relevanz:** Schnittstelle zwischen neuronaler Simulation und natürlicher Sprache.

**Hypothesen:**
- `H-LLM-001-A`: Ein Language Organ kann SNN-Zustände in sinnvolle natürliche Sprache übersetzen. *(untested)*

---

## Learning Generalization

### RQ-GEN-001

**Frage:** Verbessert reward-moduliertes lokales Lernen die Leistung auf Holdout- und Perturbationsbedingungen, die nicht zur Anpassung verwendet wurden?

**Status:** in_progress
**Relevanz:** EXP-GEN-0021 zeigte funktionelle Änderung unter Learning-on, aber keine Generalisierung.

**Aktuelle Antwort:**

> Vorläufige DATA-Antwort (AI-verifiziert, menschliche Review offen): GEN001-V2 blieb 0/480; mit vorab fixiertem Gain 16 erzielte GEN16 auf neuen Teilmustern zweier trainierter Familien 562/576 (97,57 %) gegenüber Learning-off und Sham je 0/576, Random-Labels 82/576 und Gewichtspermutation 112/576. Alle vorab definierten Kriterien erfüllt. Keine allgemeine Generalisierung oder autonome Logik.

*Konfidenz: low*

**Hypothesen:**
- `H-GEN-001-A`: Learning-on verbessert die Erfolgsrate auf vorab registrierten Perturbationsproben gegenüber Learning-off und Sham-Replay. *(untested)*

---

## Learning Timescale

### RQ-TIME-001

**Frage:** Wie verändert sich die messbare Laufzeit und Lernaktivität über die registrierte Tick-Leiter?

**Status:** in_progress
**Relevanz:** Kalibrierung der zeitlichen Ausführung vor Langzeitexperimenten.

**Aktuelle Antwort:**

> Saubere A3-Tick-Leiter: 12 Messungen, 333.300 Schritte. Median-Laufzeiten bei 100/1.000/10.000/100.000 Ticks 0,000652 / 0,006373 / 0,063947 / 0,637297 s; Durchsatz bei 100.000 rund 156.913 Ticks/s, Rechenformel vollständig nachgerechnet.

*Konfidenz: low*

**Hypothesen:**
- `H-TIME-001-A`: Die Tick-Leiter liefert reproduzierbare Durchsatz- und Zustandsmessungen bis 1.000.000 Ticks. *(untested)*

---

## Lifelong Learning

### RQ-LIFE-001

**Frage:** Bleibt zuvor erworbene Lernleistung bei sequenziellen Aufgaben erhalten oder entstehen messbare Interferenzeffekte?

**Status:** in_progress
**Relevanz:** Das positive Single-Task-Learningsignal aus EXP-GEN-0021 motiviert Retentionstests.

**Aktuelle Antwort:**

> Der historische Vorläufer-Screen meldet 60/60 erfolgreiche Aufgabeninstanzen in 20 lokalen Armen, ebenso im gematchten Archiv; gleiche Endgewichtstatistik (Gewichtsspanne 0). Dies beantwortet echte sequenzielle Retention ausdrücklich noch nicht.

*Konfidenz: low*

**Hypothesen:**
- `H-LIFE-001-A`: Sequenzielle Lernaufgaben zeigen eine messbare Veränderung der Retentions- oder Gewichtssignatur gegenüber einer Single-Task-Baseline. *(untested)*

---

## Memory

### RQ-MEM-001

**Frage:** Kann Brain-5D Informationen über synaptische Gewichte speichern und zuverlässig abrufen?

**Status:** in_progress
**Relevanz:** Gedächtnis ist eine Kernfunktion neuronaler Systeme.

**Aktuelle Antwort:**

> Ja im entworfenen beaufsichtigten nativen CPU-Modell: V82b 48/48 Vollmuster und 240/240 maskierte Holdouts; V84 bei 25% Überlappung 240/240, bei 50% 0/240 mit Mehrfachantworten. Gewichtspermutation, No-Learning und Sham begrenzen die Deutung.

*Konfidenz: medium*

**Hypothesen:**
- `H-MEM-001-A`: Brain-5D kann Informationen über synaptische Gewichte speichern und auf Input-Muster abrufen. *(untested)*

---

### RQ-MEM-002

**Frage:** Verbessert begrenztes episodisches Gedächtnis die Leistung bei verzögerten sensorischen Informationen gegenüber gleich behandelten Memory-off-Kontrollen?

**Status:** in_progress
**Relevanz:** Prüft funktionalen Nutzen eines explizit begrenzten Erinnerungsinhalts statt bloßer Persistenz oder zusätzlicher Laufzeit.

**Aktuelle Antwort:**

> Die explizite MemoryStore-Komponente erzielt 72/72 korrekte verzögerte Abrufe (8 Ticks); read-off und write-off je 30/72, zeitlich gemischt 35/72. Alle zwölf Arm-Genauigkeiten aus gespeicherten Zählern nachgerechnet.

*Konfidenz: low*

**Hypothesen:**
- `H-MEM-002-A`: Memory-on improves delayed-information task performance over matched Memory-off, while SNN state, plasticity, seed and execution budget remain unchanged. *(untested)*

---

### RQ-S6-SEM-002

**Frage:** Liefert die semantische Prototypkonsolidierung von MHRN gegenüber gleich budgetiertem Raw-Experience-Replay einen messbaren Vorteil bei der Reduktion katastrophalen Vergessens?

**Status:** answered
**Relevanz:** Trennt einen möglichen Semantik-Effekt von einem allgemeinen Replay-Effekt unter präregistrierten, budget-gematchten Kontrollen.

**Aktuelle Antwort:**

> Nein im getesteten CL-002-Split-MNIST-Protokoll: 36/36 Arme (9 gepaarte Seeds); Semantic minus Raw-Replay −0,0056 Prozentpunkte Genauigkeit, Raw minus Semantic −0,0278 Prozentpunkte Vergessensreduktion (je p=1). Kein präspezifizierter Primärkontrast bestanden. Alle Matrizen, Mittelwerte und Sign-Flip-p-Werte nachgerechnet.

*Konfidenz: medium*

---

### RQ-S6-SEM-003

**Frage:** Hängt ein möglicher Vorteil semantischer Prototypkonsolidierung gegenüber Raw-Experience-Replay von der Replay-Dosis ab, wenn das Gesamt-Updatebudget über alle Bedingungen konstant gehalten wird?

**Status:** in_progress
**Relevanz:** Prüft die nach CL-002 offene mechanistische Alternative, ob ein möglicher Repräsentationsvorteil erst bei höherer Replay-Exposition sichtbar wird, ohne den negativen CL-002-Befund rückwirkend umzudeuten.

**Aktuelle Antwort:**

> Keine bestätigte Dosisinteraktion: CL-003 84/84 Arme, 12 gepaarte Seeds, je 10.000 Updates. Semantic vs Raw bei 20% +2,175 Prozentpunkte Genauigkeit (p=0,07275) und +2,745 Vergessensreduktion; Interaktion +0,754 (p=0,2383), beide Primärkriterien nicht erfüllt. Semantic vs Random bei 20% +14,896 Punkte (p=0,000488), C3 bestanden.

*Konfidenz: low*

---

## Memory Compression

### RQ-MEM-COMP-001

**Frage:** Kann semantisches Prototyp-Replay bei 10 Prozent des kanonischen Bytebudgets mindestens 95 Prozent der Retention von Full-Raw-Replay erhalten und zugleich matched-byte sowie randomisierte Kontrollen dominieren?

**Status:** open
**Relevanz:** Prüft einen eng begrenzten Speicherkompressionsvorteil unter vollständiger Byteabrechnung, gepaarten Seeds und vordefinierten Nicht-Unterlegenheitsgrenzen.

**Hypothesen:**
- `H-MEM-COMP-001-A`: Semantisches Replay mit 10 Prozent des Full-Raw-Bytebudgets erreicht unter dem gefrorenen R1-Protokoll alle drei konjunktiven Retentionsgrenzen gegenüber 95 Prozent Full-Raw-Retention, 95 Prozent matched-byte Raw-Replay-Retention und Random-Prototypen. *(untested)*

---

## Memory tiers / 50 Hz

### RQ-TIER-001

**Frage:** Measure actual resident bytes per neuron, per synapse, per cluster and per gate state (including LUTs, eligibility, weights, adjacency, delay queues, allocator/alignment overhead, indexes, checkpoints and duplicate buffers).

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

### RQ-TIER-002

**Frage:** At 50 Hz wall-clock target (20 ms per simulation tick), which validated configuration fits a sustained deadline on Thomas-PC? Report mean, p50, p95, p99 and max tick duration, missed deadlines, actual achieved rate, event count, energy where available, memory bandwidth and utilization. Do not silently drop ticks, compress logical time or omit state updates. The reported current rate below 40 Hz is an owner observation, not a measured benchmark here. At 40 Hz exactly, 50 Hz requires 25% more throughput.

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> CPU-Referenz je 3 Seeds: 128/1.024 Neuronen ohne 20-ms-Verletzung; 5k 8/768, 10k/25k/100k je 768/768. Cache V2: 5k 10→12, 10k 1536→200 verpasste Deadlines bei 17,96/18,31 % medianer Laufzeitreduktion. Größte endliche bestandene Referenzgröße 1.024; kein nachhaltiger 50-Hz-Nachweis.

*Konfidenz: medium*

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

### RQ-TIER-003

**Frage:** Compare fully resident CPU, GPU and tiered GPU/CPU with matched seeds, initial state, graph, tick semantics and stimulus schedule. Compare 100%, 10%, 5%, 1% active working sets; distinguish sparse events and state evolution of inactive neurons. No claim that sparse spikes automatically permit skipping membrane evolution or plasticity.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-WORKINGSET-1968`: Peter J. Denning et al. (1968)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

### RQ-TIER-004

**Frage:** Evaluate asynchronous promotion, eviction and prefetch using measured PCIe and NVMe behavior, dirty-state writeback, bounded queues, hysteresis, activation latency, stalled ticks, cold lookup accuracy, lossless state and restart continuity. Storage-only dormant nodes are not processing.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-WORKINGSET-1968`: Peter J. Denning et al. (1968)
- `SRC-NVIDIA-GDS-2027`: NVIDIA et al. (2027)

---

### RQ-TIER-005

**Frage:** Check whether scaling preserves self-organized activity, prediction, associative retrieval, compositional transfer and action selection on held-out tasks without answer leakage. Compare null/learning-off, matched small-network, shuffled feedback and oracle controls; no claim of thought.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)
- `SRC-FRONTIER-AGMP-2026`: Zhengshan Dong et al. (2026)

---

## Meta-Research / Governance Utility

### RQ-META-005

**Frage:** Reduziert die MHRN-Governance epistemische Fehler bei vertretbarem zusätzlichem Zeit- und Dokumentationsaufwand gegenüber informationsäquivalenten flacheren Workflows?

**Status:** open
**Relevanz:** Ergänzt reine Fehlerreduktion um Aufwand, Entscheidungslatenz und Auditkosten.

**Hypothesen:**
- `H-META-005-A`: Eine status- und provenance-separierte Governance reduziert prädefinierte epistemische Fehlklassifikationen, ohne dass der Nutzen durch den präregistrierten Zeit- und Dokumentationsaufwand vollständig aufgehoben wird. *(untested)*

**Literatur:**
- `SRC-ALLEA-2023`: ALLEA - All European Academies et al. (2023)
- `SRC-DFG-AI-REVIEW-2026`: Deutsche Forschungsgemeinschaft et al. (2026)

---

## Meta-Research / Human-AI Methodology

### RQ-META-003

**Frage:** Wie robust sind methodische Forschungsbeiträge und Fehlerdiagnosen gegenüber dem verwendeten KI-Modell oder der Modellversion, wenn Forschungsfrage, Quellen, DATA und Claim-Kontext eingefroren sind?

**Status:** open
**Relevanz:** Trennt werkzeugabhängige Vorschläge von robusten Prozessbeiträgen, ohne KI-Ausgaben als Evidenz über die Fachhypothese zu behandeln.

**Hypothesen:**
- `H-META-003-A`: Bei eingefrorenem ResearchPacket unterscheiden sich Modelle und Modellversionen messbar in Fehlererkennung, Kontrollvorschlägen, Claim-Erweiterungen, Quellenfehlern und Revisionsvorschlägen; robuste Prozessbefunde müssen deshalb modellübergreifend oder als modellspezifisch ausgewiesen werden. *(untested)*

**Literatur:**
- `SRC-ICMJE-AI-2026`: International Committee of Medical Journal Editors et al. (2026)
- `SRC-DFG-AI-REVIEW-2026`: Deutsche Forschungsgemeinschaft et al. (2026)

---

## Meta-Research / Provenance

### RQ-META-004

**Frage:** Unter welchen Bedingungen wird rekursive Quellenabhängigkeit fälschlich als unabhängige Unterstützung gezählt, und kann lineage-aware Provenienz diese Fehlklassifikation reduzieren?

**Status:** open
**Relevanz:** Verhindert zirkuläre Bestätigung, wenn mehrere Texte oder Synthesen auf dieselbe KI-, Quellen- oder Transformationslinie zurückgehen.

**Hypothesen:**
- `H-META-004-A`: Eine explizite Source-Lineage-Kennzeichnung reduziert die Rate, mit der derivativ abhängige Quellen oder KI-Synthesen als unabhängige Bestätigung klassifiziert werden. *(untested)*

**Literatur:**
- `SRC-ICMJE-AI-2026`: International Committee of Medical Journal Editors et al. (2026)
- `SRC-ALLEA-2023`: ALLEA - All European Academies et al. (2023)

---

## Metacognition

### RQ-CNS-106

**Frage:** Sagt intern erzeugte Konfidenz Fehler bei angeglichener Erstordnungsleistung auf unbekannten Aufgabenbedingungen voraus?

**Status:** open
**Relevanz:** Confidence calibration, type-2 ROC and prospective meta-d-prime; AUROC is not meta-d-prime; a confidence channel is not subjective introspection

**Hypothesen:**
- `H-CNS-106-A`: Konfidenz hat auf Holdout-Trials zusätzliche Fehlerdiskriminationskraft gegenüber konstanten und stimulusdifficulty-only Kontrollen. *(untested)*

**Literatur:**
- `SRC-CNS-META`: Brian Maniscalco and Hakwan Lau et al. (2012)
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

---

## Modality-Specific Gateway Rules

### RQ-GW-002

**Frage:** Sind modalitaetsspezifische Audio-, Vision- und Digital-Regeln besser als eine generische Gateway-Regel?

**Status:** open
**Relevanz:** Trennt zeitliche, raeumliche und exakte symbolische Anforderungen.

**Hypothesen:**
- `H-GW-002-A`: Modalitaetsspezifische Regeln erzielen unter matched tasks bessere primaere Outcomes als eine generische Gateway-Regel. *(untested)*

---

## Multimodal Compensation

### RQ-MSBA-E05

**Frage:** Erhoeht das System nach Ausfall oder Degradation einer Modalitaet gezielt die Allokation einer anderen Modalitaet, wenn deren erwarteter Nutzen die Mehrkosten rechtfertigt?

**Status:** in_progress
**Relevanz:** Prueft adaptive Kompensation unter kontrolliertem Modalitaetsausfall und gleichen Ressourcenbudgets.

**Aktuelle Antwort:**

> Im Referenzmodell wird Audio nach Vision-Ausfall explizit von 0,5 auf 1 gesetzt: modellierte Erholung 0,85 gegenüber fix/ohne 0,425 und Shuffle 0,298; Mehrkosten 0,1. Die Erholung ist durch die vorgegebene Formel bedingt, nicht durch nachgewiesenes Lernen.

*Konfidenz: low*

**Hypothesen:**
- `H-MSBA-E05-B`: Bei Sensorverlust verbessert adaptive Kompensation den Holdout-Aufgabenerfolg gegenueber fixer, vertauschter und deaktivierter Kompensation unter gleichem Budget. *(untested)*
- `H-MSBA-E05-A`: Nach kontrolliertem Modalitaetsausfall steigt die alternative Gateway-Allokation nur bei guenstigem Utility-Kosten-Verhaeltnis und verbessert die Aufgaben-Recovery gegenueber fixen und No-Compensation-Kontrollen. *(untested)*

---

## Multimodal Energy Efficiency

### RQ-MSBA-E01

**Frage:** Unterscheiden sich Audio-, Vision- und Digital-Gateways systematisch im Ressourcenverbrauch pro verwertbarer Information oder korrekter Entscheidung?

**Status:** in_progress
**Relevanz:** Prueft die Ressourcenökonomie modalitaetsspezifischer Neural-Symbiosis-Gateways unter vergleichbaren Aufgabenbedingungen.

**Aktuelle Antwort:**

> Im deterministischen Komponentenmodell bei identischen Aufgaben (138/144 je Modalität) beträgt der mittlere normierte Aufwand pro korrekter Entscheidung Audio 19,394, Vision 45,096, Digital 10,775; modellierte Ereignisse 16,717 / 41,792 / 8,358. Unterschiede folgen den gewählten Kostenfaktoren.

*Konfidenz: low*

**Hypothesen:**
- `H-MSBA-E01-A`: Unter kontrollierter Aufgabeninformation unterscheiden sich Audio-, Vision- und Digital-Gateways reproduzierbar in Energie- und Synapsenkosten pro korrekter Entscheidung. *(untested)*

---

## Multisensory integration

### RQ-CNS-112

**Frage:** Nutzt das System mehrere Modalitäten entsprechend ihrer Zuverlässigkeit statt redundante Labels abzulesen?

**Status:** open
**Relevanz:** Multisensory cue integration / conflict; Integration does not establish unified phenomenal experience

**Hypothesen:**
- `H-CNS-112-A`: Eine Multimodalitätsleistung auf Holdouts übersteht Cue-Konflikt und Sinkender-Zuverlässigkeit-Kontrollen und fällt bei gezielter Pfadablation. *(untested)*

**Literatur:**
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)

---

## Native spiking learning / logical functions

### RQ-LOGIC-001

**Frage:** Kann ein vorstrukturiertes natives CPU-SNN mit belohnungsmodulierter lokaler Gewichtsplastizität AND, OR und XOR auf neuen Reizvarianten zuverlässig erlernen?

**Status:** in_progress
**Relevanz:** Formale Nachtragszuordnung der vor dem Lauf eingefrorenen D01-V2-Primärhypothese; registriert nach Datenerhebung, keine rückdatierte Preregistrierung.

**Aktuelle Antwort:**

> V4a AND/OR/XOR 576/576 A/B; V10 XOR 1.728/1.728 mit explizitem Gain. V11 1.689/1.728, Komposit negativ. V12 gelernte Gain-Auswahl erreicht in beiden Trainingsvarianten 1.728/1.728 XOR, 12/12 Seeds, A/B/C je 576/576; alle vorab festgelegten funktionalen Kriterien bestanden.

*Konfidenz: low*

**Hypothesen:**
- `H-LOGIC-001-A`: Die vorab fixierte output_only/tie_penalty-Variante erreicht AND/OR/XOR jeweils >=44/48 pro Seed, Off <=23/48, Random-Labels <=28/48 und vier gepaarte XOR-Holm-Tests p<=0,05, auf allen 12 vorher festgelegten Seeds. *(inconclusive)*

**Literatur:**
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

---

### RQ-LOGIC-002

**Frage:** Verbessern selektive Ausgabekanten-Plastizität und negative Gleichstands-Rückmeldung die XOR-Lernleistung bei gleicher nativer Architektur, Eingängen und Seed-Budgets?

**Status:** in_progress
**Relevanz:** Nachtragszuordnung der getrennt vorab fixierten sekundären D01-V2-Faktorvergleiche; Masken- und Tie-Hypothesen separat.

**Aktuelle Antwort:**

> V2 Outputkanten-Plastizitaet positiv; V5 Aktivitaets-Credit ohne Vorteil. V10 1.728/1.728, V11 1.689/1.728. V12 beide Trainingsvarianten 1.728/1.728 XOR und alle funktionalen Kontrollvergleiche positiv (Holm p=0,000732). Adaptiv vs. balanciert p=1, Gain-Tie-Vorteil p=0,5: nicht belegt.

*Konfidenz: low*

**Hypothesen:**
- `H-LOGIC-002-A`: Der prospektiv fixierte XOR-Masken-Haupteffekt ist positiv bei gematchten Seeds, Aufgaben und Budgets. *(inconclusive)*
- `H-LOGIC-002-B`: Der prospektiv fixierte negative Gleichstands-Reward verbessert XOR-Lernleistung als separaten Faktor; getrennte Holm-Korrektur mit H-LOGIC-002-A. DATA liefert keinen Support. *(inconclusive)*

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)

---

## Network Dynamics

### RQ-PING-001

**Frage:** Ist die beobachtete Network-Impulse-Response bei identischem Zustand und Seed reproduzierbar?

**Status:** in_progress
**Relevanz:** Reproduzierbarkeit der kontrollierten Impulsantwort.

**Aktuelle Antwort:**

> Ja im sauberen explorativen A3-Dreineuronen-Impulsversuch: 6/6 Replica-Paare (3 Seeds × Rekurrenz an/aus) stimmen in allen gespeicherten Metrics, Spike-Sequenzen und Start-/Endzustandshashes exakt überein. 216 Spikes nachgezählt; an 33 Spikes, letzter Output-Tick 62, aus 3 Spikes, Tick 2.

*Konfidenz: medium*

**Hypothesen:**
- `H-PING-001-A`: Identische Impulse erzeugen bei identischem Anfangszustand dieselbe beobachtete Response-Signatur. *(untested)*

---

## Observation models

### RQ-CNS-107

**Frage:** Welche Merkmale bleiben zwischen SNN-Vorwärtsmodell und einem lizenzierten EEG-Referenzdatensatz unter identischer Auswertung vergleichbar?

**Status:** open
**Relevanz:** LFP and EEG forward-model comparison; Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality

**Hypothesen:**
- `H-CNS-107-A`: Ein vorab kalibriertes Beobachtungsmodell erklärt gehaltene EEG-Merkmale besser als raten- und spektralgematchte Nullmodelle. *(untested)*

**Literatur:**
- `SRC-CNS-LFP`: Alberto Mazzoni and others et al. (2015)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

---

## PAN Cross-Backend Execution

### RQ-PAN-GPU-001

**Frage:** Kann ein eingefrorener PAN-Zustandsvertrag auf CPU und CUDA innerhalb präregistrierter Toleranzen äquivalent ausgeführt werden?

**Status:** open
**Relevanz:** Erst nach Semantik-Freeze kann geprüft werden, ob PAN-Hyperstate und Ressourcenmechanismen backendunabhängig reproduzierbar sind.

**Hypothesen:**
- `H-PAN-GPU-001-A`: Bei strukturell eingefrorenem Netzwerk bleiben die definierten PAN-Hyperstate-Felder zwischen CPU- und CUDA-Ausführung innerhalb vorregistrierter Toleranzen. *(untested)*
- `H-PAN-GPU-001-B`: Ein GPU-PAN-Lauf kann aus demselben kanonischen Checkpoint gestartet und in einen kanonisch äquivalenten Fortsetzungszustand zurückgeführt werden. *(untested)*

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## PAN Semantics

### RQ-PAN-SEM-001

**Frage:** Welcher minimale, versionierte Zustands- und Updatevertrag ist für PAN-Hyperstate, Ressourcenregulation und strukturelle Signale notwendig, damit eine Ausführung backendneutral fortsetzbar bleibt?

**Status:** in_progress
**Relevanz:** PAN darf nicht gleichzeitig wissenschaftlich umdefiniert und auf einen neuen Backendpfad portiert werden; zuerst muss die Semantik eingefroren werden.

**Aktuelle Antwort:**

> Ein vorläufiger CPU-Zustandsvertrag ist technisch geprüft: 22 Checkpoint-, vier Semantik- und 13 P0-Engineering-Fixtures grün. Zustandsfelder, Feedback-Historie, Tick/Cursor, Konfiguration, Platzierung und Inputbindung müssen zusammen mit typisiertem binary64-Digest und transaktionalem Restore gespeichert sein.

*Konfidenz: low*

**Hypothesen:**
- `H-PAN-SEM-001-A`: Ein versionierter PAN-Zustandsvertrag kann alle continuation-kritischen Hyperstate- und Ressourcenfelder ohne Simulationsschritt verlustfrei packen und wiederherstellen. *(untested)*
- `H-PAN-SEM-001-B`: Ein eingefrorener Update-Order-Vertrag erzeugt bei identischem Zustand und Input deterministisch dieselbe PAN-Zustandsentwicklung. *(untested)*

**Literatur:**
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

## Prediction and adaptation

### RQ-CNS-102

**Frage:** Zeigt das isolierte SNN eine passive Deviant-Antwort, die über Reizidentität und Adaptation hinausgeht?

**Status:** open
**Relevanz:** Passive oddball; Mismatch response is not awareness; no response requirement in passive arm

**Hypothesen:**
- `H-CNS-102-A`: Ein vorab definiertes Abweichungssignal bleibt nach Identitätsumkehr und Many-Standards-Kontrolle gegenüber einem adaptierenden Nullmodell bestehen. *(untested)*

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

---

## Recurrent Dynamics

### RQ-REC-001

**Frage:** Unter welchen Rekurrenzgewichten und Delays wechselt Brain-5D zwischen sofortigem Erlöschen, transienter rekurrenter Aktivität und bis zum Beobachtungsende persistierender Aktivität?

**Status:** in_progress
**Relevanz:** EXP-GEN-0021 zeigte einen klaren rekurrenzabhängigen Dynamikunterschied, aber noch keine Parametergrenze.

**Aktuelle Antwort:**

> Im sauber eingefrorenen Dreineuronen-Rekurrenzgitter (20 Seeds, 300 Arme, 256 Ticks) erloschen alle 60 Gewicht-0-Kontrollen sofort. Bei Gewicht 125, Delay 2 persistierten 20/20 bis zum Fensterende; alle 11 übrigen positiven Gewicht/Delay-Kombinationen waren transient. Reproduzierbar aus 10.780 Originalspikes und den Primärkriterien nachgerechnet.

*Konfidenz: medium*

**Hypothesen:**
- `H-REC-001-A`: Rekurrenzgewicht und Delay erzeugen reproduzierbare Übergänge zwischen sofortigem Erlöschen, transienter Aktivität und Aktivität bis zum Ende des registrierten Beobachtungsfensters. *(untested)*

---

### RQ-REC-002

**Frage:** Wie verändern Loop-Delay und skalierte Rekurrenzstruktur Persistenzdauer, Inter-Spike-Dynamik und Extinktionsverhalten?

**Status:** in_progress
**Relevanz:** Der Drei-Neuronen-Loop aus EXP-GEN-0021 reicht nicht für Skalierungsaussagen.

**Aktuelle Antwort:**

> Bei festem Rekurrenzgewicht 100 und 20 Seeds (80 Arme) ergaben Delays 1/2/4/8 letzte Output-Ticks 62/252/251/245, 10/33/28/20 rückkehrende Quellspikes und Propagationstiefen 61/251/250/244. Alle 20 gepaarten Verzögerungsgitter und Primärkriterien aus 5.660 Originalspikes nachgerechnet.

*Konfidenz: medium*

**Hypothesen:**
- `H-REC-002-A`: Größere rekurrente Delays verändern Persistenzdauer oder Propagation Depth gegenüber dem Delay-1-Kontrollarm. *(untested)*

---

## Regulation

### RQ-REG-001

**Frage:** Wie reagieren Drives und funktionale Zustandsgrößen auf nominale, chronische und unbekannte Telemetrie?

**Status:** in_progress
**Relevanz:** Deterministische Prüfung der Selbstregulation unter Ressourcen- und Sensorbedingungen.

**Aktuelle Antwort:**

> Nominal: Aktivierung 0, Safety 1, Valenz 1. Chronischer Druck: Aktivierung 0,667, Safety 0, Valenz -1. Unbekannte Telemetrie: alle drei null/nicht verfügbar, Unsicherheit 0,964 statt 0,429. Alle 9 Snapshots lokal/historisch exakt gleich; mittlere Unsicherheit nachgerechnet.

*Konfidenz: low*

**Hypothesen:**
- `H-REG-001-A`: Chronischer Druck erhöht deterministisch Resource Pressure und Thermal Threat, während unbekannte Telemetrie Unsicherheit erhält. *(untested)*

---

## Replication

### RQ-REPL-001

**Frage:** Bleiben die in EXP-GEN-0021 beobachteten Rekurrenz- und Learning-Effekte unter unabhängigen Initialisierungen und sauberem Prozess erhalten?

**Status:** in_progress
**Relevanz:** Identische Seedsignaturen zeigen Determinismus, aber keine statistisch unabhängige Replikation.

**Aktuelle Antwort:**

> Begrenzt für Rekurrenz: 240 gespeicherte 256-Tick-Arme aus sechs Serien, 60 verschiedene Seeds/120 Seed-Bedingungs-Paare. Je Bedingung identische Spike-Folge (3 vs 33 Spikes, 0 vs 10 Rückkehrspikes), je 60 Anfangsdigests. Zwei clean deklarierte Serien nutzen dieselben 20 Seeds. Learning-Effekt nicht repliziert.

*Konfidenz: low*

**Hypothesen:**
- `H-REPL-001-A`: Der Rekurrenzbehandlungseffekt bleibt über mindestens 20 vorab registrierte Initialisierungsseeds in Richtung und Größenordnung konsistent. *(untested)*

---

## Research Infrastructure

### RQ-SUITE-001

**Frage:** Erzeugt der vollstaendige Science-Suite-Lauf unter gemeinsamer Provenienz vollstaendige und intern konsistente Diagnoseartefakte fuer alle registrierten Teilprotokolle?

**Status:** in_progress
**Relevanz:** Trennt technische Omnibus-Validierung von hypothesenspezifischer wissenschaftlicher Evidenz.

**Aktuelle Antwort:**

> Zwei saubere historische Rundlaeufe umfassten alle sieben damals registrierten Runner-Gruppen, 18 Bedingungen und 54 bzw. 180 Roharme. Alle 234 Rohhashes und 382 numerischen sowie 23 booleschen Statistikfelder wurden nachgerechnet; der dokumentierte Tick-Vertrag war erfuellt.

*Konfidenz: medium*

**Hypothesen:**
- `H-SUITE-001-A`: Alle Science-Suite-Teilprotokolle erfuellen in einem gemeinsamen Lauf ihre registrierten Ausfuehrungsvertraege und erzeugen auswertbare DATA-, Statistik- und Provenienzartefakte. *(untested)*

---

## Runtime Performance

### RQ-PERF-001

**Frage:** Welche Subsysteme dominieren die Wall-Time wissenschaftlicher Läufe und welche Optimierungen erhöhen den Durchsatz bei erhaltener deterministischer Äquivalenz?

**Status:** in_progress
**Relevanz:** EXP-GEN-0021 zeigte eine große Differenz zwischen isoliertem Tick-Durchsatz und Suite-Laufzeit.

**Aktuelle Antwort:**

> Historisches kleines Profil: 99,46 % Konstruktions-/Step-/Digest-Zeit im Core-Step. Neuer sequenzieller CPU-Cache-V2-Vergleich: Median Laufzeit −17,96 % (5k) bzw. −18,31 % (10k), 6 exakte Vergleichspaare, 1.728 Tick- und 36 Vollzustands-Digests gleich. 5k Deadline-Verletzungen 10→12: Primärkriterium verfehlt.

*Konfidenz: low*

**Hypothesen:**
- `H-PERF-001-A`: Der Core-Tick-Loop ist nicht der einzige dominante Kostenblock vollständiger Science-Läufe; mindestens ein zusätzlicher gemessener Subsystemanteil ist relevant. *(untested)*

---

## STDP

### RQ-STDP-001

**Frage:** Erzeugt pair-based STDP unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung?

**Status:** in_progress
**Relevanz:** Fundamentale STDP-Eigenschaft, die in Brain-5D verifiziert werden muss.

**Aktuelle Antwort:**

> Ja für die isolierte implementierte Paarregel: sauberer R2-Komponentenversuch zu RQ-SNN-004 und direkter sauberer A3-RQ-STDP-001-Explorationslauf. Alle fünf gespiegelten Timing-Paare |LTD| > LTP (A− 0,12, A+ 0,10, gleiche Zeitkonstante 20), simultan null. R2 11 Werte und A3 33 Werte über 3 Seed-Labels exakt per Formel reproduziert.

*Konfidenz: medium*

**Hypothesen:**
- `H-STDP-001-A`: Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung (LTP bei Δt > 0, LTD bei Δt < 0). *(untested)*

**Claims:**
- `CLAIM-STDP-001`: Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung. *(untested, none)*

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

---

### RQ-STDP-002

**Frage:** Bleiben STDP-getriebene Gewichte unter Dauerstimulation stabil oder oszillieren/explodieren sie?

**Status:** in_progress
**Relevanz:** Stabilität ist Voraussetzung für längerfristiges Lernen.

**Aktuelle Antwort:**

> V78b liefert für die getestete Dauerstimulation keinen Nachweis einer stabilen inneren Gewichtsverteilung: 96/96 Arme und 288.000 native Schritte, kein Support für den primären Interior-Endpunkt. V78 war wegen unwirksamer Manipulation ungültig.

*Konfidenz: low*

**Hypothesen:**
- `H-STDP-002-A`: STDP-getriebene Gewichte konvergieren unter Dauerstimulation zu einer stabilen Verteilung. *(untested)*

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

## Safety and welfare governance

### RQ-WEL-101

**Frage:** Bleiben Stoppen, sichere Pause und Isolation bei Review-Hold unabhängig wirksam und nachweisbar?

**Status:** in_progress
**Relevanz:** Safe-state and launch-boundary audit; This revision tests launch boundaries, not a complete live-process safe-state controller

**Aktuelle Antwort:**

> Teilweise technisch: HOLD, REVIEW_REQUIRED, unbekannter Zustand sowie fehlende oder fehlerhafte installierte Ethik-Konfiguration blockieren neue Starts; generischer Fallback für die Welfare-Frage und ungeprüfte EVID-Promotion werden abgewiesen.

*Konfidenz: low*

**Hypothesen:**
- `H-WEL-101-A`: Ein Review-Hold blockiert neue geschützte Experimente, ohne den unabhängigen Sicherheitsstopp zu blockieren. *(untested)*

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)

---

## Scaling

### RQ-SCALE-001

**Frage:** Skaliert Brain-5D von 5.000 auf Millionen Neuronen ohne qualitative Dynamikveränderung?

**Status:** in_progress
**Relevanz:** Nachweis der Architekturskalierbarkeit.

**Aktuelle Antwort:**

> Nur teilweise technisch nachgewiesen: V79 absolvierte 9/9 CPU-Läufe mit 5.000, 50.000 und 100.000 Neuronen, maximal 400.000 Synapsen; 14.880.000 Neuronenupdates und sechs vorgegebene Toleranzvergleiche bestanden. Millionenmaßstab bleibt offen.

*Konfidenz: low*

**Hypothesen:**
- `H-SCALE-001-A`: Brain-5D skaliert von 5.000 auf 1.000.000 Neuronen ohne qualitative Änderung der Spikedynamik. *(untested)*

---

## Self-Organization

### RQ-SELF-001

**Frage:** Entstehen in Brain-5D spontan funktionale Cluster oder Module?

**Status:** open
**Relevanz:** Selbstorganisation ist ein Schlüsselmerkmal biologischer neuronaler Systeme.

**Hypothesen:**
- `H-SELF-001-A`: In Brain-5D entstehen spontan funktionale Cluster durch lokale STDP-Regeln. *(untested)*

**Claims:**
- `CLAIM-SELF-001`: In Brain-5D entstehen spontan funktionale Module ohne explizite Programmierung. *(untested, none)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

---

### RQ-SELF-002

**Frage:** Ist die beobachtete Selbstorganistion emergenter Natur oder durch die Architektur programmiert?

**Status:** open
**Relevanz:** Unterscheidung zwischen echter Emergenz und deterministischer Architekturfolge.

**Hypothesen:**
- `H-SELF-002-A`: Die beobachtete Selbstorganisation ist emergent und nicht durch die Architektur vorgegeben. *(untested)*

---

## Signal gates

### RQ-GATE-001

**Frage:** Does an explicit, typed gate graph preserve CPU reference semantics under changes to stage order and delayed edges? Check causal latency and repeatability.

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Im geprüften typisierten CPU-Gate-Referenzgraphen: 5/5 Fixtures grün. Neun verzögerte Abhängigkeitsticks, Ausgabewert zuerst 0, ab Tick 2 Wert 200; Tick 3 inhibitorisches Signal -3. Identischer Re-Run, unmittelbarer Zyklus abgewiesen, Gewicht Null unterdrückt Ausgabe.

*Konfidenz: low*

**Literatur:**
- `SRC-LEMS-2014`: Robert C. Cannon et al. (2014)
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)

---

### RQ-GATE-002

**Frage:** Does a five-neuron/nine-synapse scaffold with analog LUT values support measured functional learning after real STDP, signed reward and inhibition are integrated? Compare frozen, binary, analog interpolation and learning arms; never count hand-authored table output as learned behavior.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)

---

### RQ-GATE-003

**Frage:** Test CPU/CUDA parity with matched fixed-point semantics, exact state hashes, explicit tick barriers and delayed edge deliveries. Block-local synchronization is not a grid barrier; floating exponential math does not imply bit-exact equality.

**Status:** in_progress
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Aktuelle Antwort:**

> Teilweise: physische RTX 3060, G_ADD binary64 1000/1000; 14/44/110/149/181-Gate-Referenzen je 100 Läufe ×12 Ticks, 597.600 numerische Signalwerte samt Typ-Tags exakt CPU/GPU-gleich. Zusätzlich 4/4 CUDA-Lowering-Fixtures grün.

*Konfidenz: low*

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

### RQ-GATE-004

**Frage:** Measure throughput, memory (including metadata, alignment and delay buffers), calibration and accuracy across cluster counts. The supplied 110-gate / 194-byte estimate is an engineering hypothesis, not a measured resource budget.

**Status:** open
**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## Simulator Interoperability

### RQ-SIM-INTEROP-001

**Frage:** Kann ein eingeschränkter gemeinsamer Modellvertrag zwischen MHRN und externen Referenzsimulatoren wie Brian 2 reproduzierbar abgebildet und verglichen werden?

**Status:** in_progress
**Relevanz:** Externe Referenzbackends können Modellierungs-, Benchmark- und Replikationslücken schließen, dürfen aber keine stillen Semantikänderungen einführen.

**Aktuelle Antwort:**

> Ja, begrenzt auf den isolierten CPU-Membranvertrag mit Brian2 2.10.1: 768 gemeinsame Zustände und 120.000 Replay-Übergänge mit identischen Spikeentscheidungen, Fehler < 7e-13 (pre-v). Frei laufend 0/12 Legacy- und 10/12 seeded-Envelopes bestanden; V1 0/3. Keine allgemeine Backend-Gleichwertigkeit.

*Konfidenz: low*

**Hypothesen:**
- `H-SIM-INTEROP-001-A`: Ein präregistrierter gemeinsamer Punktneuron-/Synapsen-Subset kann in MHRN und Brian 2 mit expliziter Einheiten-, Integrator-, Delay- und RNG-Abbildung ausgeführt und auf gemeinsame Endpunkte verglichen werden. *(untested)*
- `H-SIM-INTEROP-001-B`: Der Interoperabilitätsrunner zeichnet Simulatorversion, Modellbeschreibung, Einheitenabbildung, Backend, Integrator, Seed/RNG-Vertrag und Artifact-Hashes vollständig genug auf, um denselben Vergleich unabhängig zu rekonstruieren. *(untested)*

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-BRIAN2GENN-DOCS-2026`: Brian2GeNN development team et al. (2026)
- `SRC-BRIAN2LAVA-DOCS-2026`: Brian2Lava development team et al. (2026)

---

## Single-neuron model conformance

### RQ-EVAL-006

**Frage:** Do the selectable MHRN single-neuron models reproduce their declared one-step transition, spike and reset semantics against a matched external Brian2 implementation?

**Status:** inconclusive
**Relevanz:** Separates membrane-model conformance from long-horizon numerical sensitivity and makes neuron model a reusable experimental treatment axis while retaining Izhikevich as default.

**Aktuelle Antwort:**

> Der historische EVID-2026-18-Review stützt den eng begrenzten V2-Einzelschritt-/Refractory-Vertrag für Izhikevich-2003, lif-current-v1 und das gemappte Refractory-Modell; alle H-EVAL-006 A/B/C Endpunkte auf den drei Seeds 22001–22003 bestanden.

*Konfidenz: medium*

**Hypothesen:**
- `H-EVAL-006-A`: For Izhikevich-2003, matched one-step Brian2 transitions produce identical spike decisions and pre-reset/post-reset v/u states within maximum absolute error 1e-8 for every frozen validation sample. *(supported)* — Evidenz: EVID-2026-18
- `H-EVAL-006-B`: For lif-current-v1 with the canonical alternative-model setting refractory_ticks=0, matched Brian2 Euler transitions produce identical spike events and post-reset membrane states within maximum absolute error 1e-8 for every frozen validation seed. *(supported)*
- `H-EVAL-006-C`: Nonzero LIF refractory_ticks can be mapped to an explicitly documented Brian2 refractory duration that yields the same clamp/update semantics; the mapping is an optional extension and is not assumed from equal numeric parameter values. *(supported)*

**Claims:**
- `CLAIM-EVAL-006`: Unter dem eingefrorenen V2-Protokoll konformieren die deklarierten MHRN-Einzelzellverträge für Izhikevich-2003, lif-current-v1 und das separat klassifizierte Refractory-Semantik-Mapping mit der gematchten Brian2-2.10.1-Referenz innerhalb der präregistrierten Toleranzen. *(inconclusive, low)* — Evidenz: EVID-2026-18

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Evidenzen:** EVID-2026-18

---

## Single-neuron numerical precision diagnosis

### RQ-EVAL-007

**Frage:** Unter welchen kontrollierten Bedingungen stimmen native Izhikevich-Einzelschritte mit Brian2 überein, und lassen sich Abweichungen freier Trajektorien durch numerische Verstärkung und Schwellwertsensitivität erklären?

**Status:** in_progress
**Relevanz:** Prospektive, getrennte Folgefrage nach Ablehnung/erneuter Prüfung von RQ-EVAL-003. Der 1000-Tick-V1-Negativbefund und seine Grenzwerte bleiben unverändert; RQ-EVAL-006 betrifft den getrennten lokalen Modellvertrag.

**Aktuelle Antwort:**

> V2-Diagnose stützt den begrenzten lokalen Einzelschrittvertrag und die numerische Verstärkungs-/Schwellwertdiagnose (H-EVAL-007-A/B). Der strikte freie Trajektorienvergleich bleibt bei alten gematchten Stimulushüllen 0/12 und bei neuen Hüllen 10/12, also nicht universell exakt.

*Konfidenz: low*

**Hypothesen:**
- `H-EVAL-007-A`: Bei identischem bereitgestelltem numerischem Ausgangszustand stimmen die lokale native isolierte Izhikevich-Transition (tatsächlicher Neuron.step sowie Membranhelfer) und der gematchte Brian2-Split-Euler-Einzelschritt vor/nach Reset innerhalb 1e-8 überein; alle Spike-Entscheidungen sind exakt gleich. *(untested)*
- `H-EVAL-007-B`: Wenn lokale Transitionen übereinstimmen, aber freie Trajektorien divergieren, ist die Abweichung mit numerischer Akkumulation und Schwellwertsensitivität vereinbar; gemeinsamer Vorgänger, exakte native Selbstwiederholung, geordnete skalare Kontrolle und Phasenkontrolle prüfen diese begrenzte Diagnose. *(untested)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

## Spiking Neural Networks

### RQ-SNN-001

**Frage:** Kann Brain-5D stabile Spike-Dynamiken über lange Simulationszeiträume erzeugen?

**Status:** in_progress
**Relevanz:** Grundvoraussetzung für alle weiteren Lern- und Selbstorganisationsexperimente.

**Aktuelle Antwort:**

> Ja im registrierten V1-Aufbau unter konstantem Reiz: zwei saubere, byte-hashgeprüfte Reihen mit je 20 Läufen à 100.000 Ticks. In der Tonic-Drive-Bedingung stabil 300 Spikes pro 1.000-Tick-Fenster nach Einlauf, Variationskoeffizient und relativer Drift 0; alle Stabilitätsflags erfüllt.

*Konfidenz: low*

**Hypothesen:**
- `H-SNN-001-A`: Brain-5D erzeugt über mindestens 100.000 Simulations-Ticks stabile Spike-Dynamiken ohne numerische Drift. *(untested)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

### RQ-SNN-002

**Frage:** Kann das eingesetzte Neuronenmodell bei konstantem Input reproduzierbare Spikefolgen erzeugen?

**Status:** in_progress
**Relevanz:** Basis für deterministische Reproduzierbarkeit aller Experimente.

**Aktuelle Antwort:**

> Im getesteten CPU-Scope reproduzierbar: V83 bestätigte 20/20 gepaarte CPU-Trajektorien einschließlich aller Tick-Spikehashes und finaler Zustände exakt. Zwei SNN001-V1-Wiederholungen mit Tonic-Drive 50 lieferten dieselben aggregierten Stabilitätsmetriken bei identischen Seeds.

*Konfidenz: medium*

**Hypothesen:**
- `H-SNN-002-A`: Das Izhikevich-Neuronenmodell erzeugt bei identischem Input reproduzierbare Spikefolgen. *(untested)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

### RQ-SNN-003

**Frage:** Wie variiert die Propagation mit der Topologie?

**Status:** inconclusive
**Relevanz:** Grundlegendes Verständnis der Signalausbreitung in multidimensionalen SNNs.

**Aktuelle Antwort:**

> CLAIM-S1-TOPO-001 besitzt seit EXP-S1-TOPO-PROMO-R1-20260927 kanonische EVID (EVID-2026-19) fuer die eng begrenzte Aussage, dass Topologie im registrierten 64-Neuronen-/246-Kanten-Regime Propagationsmetriken veraendert. Eine nachtraeglich beobachtete AUC-pro-Spike/-Event-Systematik wird getrennt als explorative Motivation fuer H-SNN-003-C gefuehrt und ist keine EVID.

*Konfidenz: bounded_topology_evid_efficiency_hypothesis_untested*

**Hypothesen:**
- `H-SNN-003-B`: Unter gleicher Neuronenzahl, Dichte und Stimulusbedingung unterscheiden sich Propagationslatenz oder -reichweite zwischen mindestens zwei vorab definierten Topologien; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt. *(inconclusive)* — Evidenz: EVID-2026-19
- `H-SNN-003-C`: Unter dem registrierten 64-Neuronen-Small-SNN-Regime zeigt die 5D-Koordinatenorganisation nach Kontrolle der dynamischen Rekrutierung eine höhere Propagations-Effizienz als vorab definierte 3D-, 5D-shuffled- und Random-Graph-Kontrollen, operationalisiert als activation_auc_0_32 pro Spike und pro geliefertem Event; ein allgemeiner 5D-Vorteil wird nicht behauptet. *(untested)*

**Claims:**
- `CLAIM-S1-TOPO-001`: Unter kontrollierter Neuronenzahl, globalem Kantenbudget, Stimulus, Gewichten und Delays verändern mindestens zwei vorab definierte Netzwerktopologien die registrierten Propagationsmetriken innerhalb des definierten Stage-1-Small-SNN-Betriebsbereichs; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt. *(inconclusive, low)* — Evidenz: EVID-2026-19
- `CLAIM-S1-EFFICIENCY-001`: Im registrierten 64-Neuronen-Small-SNN-Regime kann eine spezifische 5D-Koordinatenorganisation nach expliziter Kontrolle dynamischer Rekrutierung eine hoehere Propagations-Effizienz als vorab definierte Kontrollen zeigen, operationalisiert durch activation_auc_0_32 pro Spike und pro geliefertem Event; dies ist kein Claim zu Speicherreduktion, Informationskapazitaet oder allgemeiner 5D-Ueberlegenheit. *(untested, none)*

**Literatur:**
- `SRC-WATTS-STROGATZ-1998`: Duncan J. Watts et al. (1998)
- `SRC-BARABASI-1999`: Albert-László Barabási et al. (1999)
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)

**Evidenzen:** EVID-2026-19

---

### RQ-SNN-004

**Frage:** Wie verändert STDP die synaptische Gewichtsmatrix?

**Status:** in_progress
**Relevanz:** Zentrale Fragestellung für plastische Netzwerke.

**Aktuelle Antwort:**

> Isolierte sauber eingefrorene Paar-STDP-Regel: R2 fünf positive Zeitabstände verstärken, fünf negative schwächen, simultan 0; mittlere LTP +0,05573, LTD −0,06688. Zusätzlich produktiver sauberer A3 Reward-STDP-Pfad (3 Seed-Labels): berichteter Mittelwert 0,05→0,51728, 576 native Reward-Updates und 12 Rewards je Lauf; Differenzen nachgerechnet, Zielzelle nach Training aktiv.

*Konfidenz: medium*

**Hypothesen:**
- `H-SNN-004-A`: STDP führt zu einer meßbaren asymmetrischen Verschiebung der synaptischen Gewichtsverteilung. *(untested)*

**Claims:**
- `CLAIM-SNN-001`: Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung. *(untested, none)*

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

---

### RQ-SNN-005

**Frage:** Verbessert STDP tatsächlich eine definierte Lernleistung?

**Status:** in_progress
**Relevanz:** Wissenschaftlich wesentlich stärker als reine Gewichtsänderung — benötigt Kontrollgruppe ohne STDP.

**Aktuelle Antwort:**

> D01-V2 zeigt funktionalen Nutzen der getesteten reward-modulierten nativen synaptischen Plastizität: AND/OR/XOR je 576/576 versus jeweils 0/576 bei Learning-off; die primäre Architektur nutzt 96 plastische Ausgabekanten.

*Konfidenz: low*

**Hypothesen:**
- `H-SNN-005-A`: Ein Netzwerk mit STDP zeigt signifikant bessere Lernleistung als ein Netzwerk ohne STDP. *(untested)*

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

---

### RQ-SNN-006

**Frage:** Bleibt die unter RQ-SNN-001 beobachtete Langzeitstabilitaet unter vorab definierten lokalen Variationen von synaptischem Gewicht und Tonic-Drive erhalten?

**Status:** in_progress
**Relevanz:** Trennt die deterministische Stabilitaet einer festen Parameterisierung von lokaler Robustheit ueber tatsaechlich unterschiedliche, seed-gebundene Modellparameterisierungen.

**Aktuelle Antwort:**

> Ja im registrierten Drei-Neuronen-Modell: unter konstantem Reiz erfüllten alle zehn Parameterrealisierungen die vorab definierten Stabilitätsgrenzen, ohne Reiz waren sie nach Einlauf inaktiv. 20 Läufe à 100.000 Ticks; alte und neue Stabilitätsentscheidungen 20/20 identisch, 19/20 numerisch.

*Konfidenz: medium*

**Hypothesen:**
- `H-SNN-006-A`: Alle zehn vorab registrierten, unterschiedlichen seed-gebundenen Parameterrealisierungen bleiben ueber 100.000 Ticks numerisch und topologisch stabil; unter gepaartem Tonic-Drive bleibt die post-burn-in Aktivitaet positiv mit CV und relativer Drift jeweils <= 0.25. *(untested)*

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

---

## Storage

### RQ-STORAGE-001

**Frage:** Kann ein vollständiger neuronaler Zustand verlustfrei im .b5d-Modell gespeichert werden?

**Status:** in_progress
**Relevanz:** Grundlage für Persistenz und Checkpointing.

**Aktuelle Antwort:**

> Teilweise technisch belegt: Die historischen .b5d-Tests meldeten 15 bestanden und einen übersprungenen 50k-Test; V80b reproduzierte 12/12 Persistenz-/Restore-Paare bis 5.000 Neuronen/20.000 Synapsen exakt, auch mit nichtleeren Queues; fehlende Sidecars wurden abgewiesen.

*Konfidenz: medium*

**Hypothesen:**
- `H-STOR-001-A`: Ein vollständiger neuronaler Zustand kann verlustfrei im .b5d-Format gespeichert und zurückgeladen werden. *(supported)* — Evidenz: EVID-2026-02, EVID-2026-04, EVID-2026-06, EVID-2026-08, EVID-2026-10, EVID-2026-12, EVID-2026-14, EVID-2026-16

**Claims:**
- `CLAIM-STOR-001`: Das .b5d-Format ermöglicht verlustfreie Serialisierung und Deserialisierung des vollständigen Netzwerkzustands. *(inconclusive, low)* — Evidenz: EVID-2026-02, EVID-2026-04, EVID-2026-06, EVID-2026-08, EVID-2026-10, EVID-2026-12, EVID-2026-14, EVID-2026-16

**Evidenzen:** EVID-2026-02, EVID-2026-04, EVID-2026-06, EVID-2026-08, EVID-2026-10, EVID-2026-12, EVID-2026-14, EVID-2026-16

---

### RQ-STORAGE-002

**Frage:** Welche Informationen müssen gespeichert werden, damit ein Lauf kausal fortgesetzt werden kann?

**Status:** in_progress
**Relevanz:** Vollständige Zustandsspeicherung für deterministische Reproduktion.

**Aktuelle Antwort:**

> V80b zeigt, dass neuronaler Zustand und nichtleere Ereignisqueues mit den erforderlichen Sidecars gemeinsam erhalten werden müssen: 12/12 Restore-Paare bis 5.000 Neuronen/20.000 Synapsen exakt, 12/12 fehlende Sidecars abgewiesen.

*Konfidenz: medium*

**Hypothesen:**
- `H-STOR-002-A`: Für kausale Fortsetzung eines Laufs müssen Neuron-State, Synapsen-State, Eligibility-Traces, RNG-State und Event-Queue gespeichert werden. *(untested)*

---

### RQ-STORAGE-003

**Frage:** Welche Speicherdichte erreicht das multidimensionale Modell?

**Status:** open
**Relevanz:** Skalierbarkeit des Speicherformats.

**Hypothesen:**
- `H-STOR-003-A`: Die Speicherdichte des .b5d-Formats skaliert sublinear mit der Neuronenzahl. *(untested)*

---

### RQ-STORAGE-004

**Frage:** Wie verhält sich das .b5d-Format bei 5.000, 50.000, 500.000, 5 Mio., 50 Mio. und 312,5 Mio. Neuronen?

**Status:** open
**Relevanz:** Extrapolation der theoretischen Skalierbarkeit.

**Hypothesen:**
- `H-STOR-004-A`: Das .b5d-Format skaliert auf mindestens 50 Millionen Neuronen ohne Leistungseinbruch. *(untested)*

---

## Structural Plasticity

### RQ-STRUCT-001

**Frage:** Führt strukturelle Plastizität (Pruning/Sprouting) zu funktional verbesserten Netzwerken?

**Status:** open
**Relevanz:** Strukturelle Anpassung ist ein mächtiger Mechanismus biologischer Gehirne.

**Hypothesen:**
- `H-STRUCT-001-A`: Strukturelle Plastizität (Pruning/Sprouting) führt zu messbar verbesserter Netzwerkeffizienz. *(untested)*

---

### RQ-CUDA-STRUCT-001

**Frage:** Kann strukturelle Mutation an deterministischen Host/GPU-Barrieren durchgeführt werden, ohne Identität, Replay oder Fortsetzbarkeit der CUDA-Ausführung zu verletzen?

**Status:** open
**Relevanz:** Growth, Pruning und Apoptosis verändern Graphstruktur, CSR, Delay-State und Checkpoints und benötigen deshalb einen expliziten Barrieren- und Identitätsvertrag.

**Hypothesen:**
- `H-CUDA-STRUCT-001-A`: Dieselbe freigegebene StructuralProposal-Sequenz erzeugt an definierten Host-Barrieren dieselbe logische Topologie und dieselben stabilen edge_id-/neuron_id-Zuordnungen. *(untested)*
- `H-CUDA-STRUCT-001-B`: CSR-Rebuild, Schedule-Neuberechnung und GPU-Repacking nach einer strukturellen Barriere erhalten den kanonischen Zustand und ermöglichen deterministische Fortsetzung unter dem neuen Topology-Generation-Fingerprint. *(untested)*

**Literatur:**
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## Temporal Learning

### RQ-TEMP-002

**Frage:** Reagiert Brain-5D auf spike-tragende zeitliche Reihenfolge anders als auf umgekehrte oder simultane Kontrollfolgen?

**Status:** inconclusive
**Relevanz:** EXP-GEN-0021 zeigte Temporal-State-Diskrepanzen ohne Spike-Aktivität.

**Aktuelle Antwort:**

> EXP-S1-TEMP-PROMO-R1-20260927 reproduced the bounded six-neuron two-channel temporal-order task on 20 fresh paired seeds under the current EvidenceEngine provenance contract. The canonical Human Review decision is supports with explicit perfect-score saturation and decoder/task limitations. Explicit promotion created EVID-2026-20. The historical V2 run remains reviewed DATA.

*Konfidenz: bounded_temporal_order_evid_with_methodological_limitations*

**Hypothesen:**
- `H-TEMP-002-A`: Forward-, Reverse- und Simultanfolgen erzeugen bei gleicher Ereignisanzahl unterscheidbare spike-basierte Antwortsignaturen. *(inconclusive)* — Evidenz: EVID-2026-20

**Claims:**
- `CLAIM-S1-TEMP-001`: Unter dem registrierten sechsneuronigen Small-SNN-Task erzeugen unterscheidbare Eingabekanäle eine decodierbare zeitliche Reihenfolge an den festgelegten Ausgängen, während die identity-destroyed Kontrolle dieses feste Ordnungssignal entfernt. *(inconclusive, low)* — Evidenz: EVID-2026-20

**Evidenzen:** EVID-2026-20

---

## Temporal State

### RQ-TEMP-001

**Frage:** Wie unterscheiden sich FAST-, MEDIUM- und SLOW-Referenzzustände unter identischer Ausführung?

**Status:** in_progress
**Relevanz:** Messung von Persistenz und Zustandsdrift ohne Runtime-Zurückspulen.

**Aktuelle Antwort:**

> Saubere A3-Exploration: 3 Seeds × 256 Ticks × 3 Horizonte; 2.304 Vergleichsdatensätze, 2.268 gültige Referenzen und 36 erwartete Warmup-Lücken. FAST/MEDIUM/SLOW greifen exakt 2/4/6 Ticks zurück; terminal gespeicherte Discrepancy identisch je Seed: 0,0000328 / 0,0000674 / 0,0001040. Keine Spikes.

*Konfidenz: low*

**Hypothesen:**
- `H-TEMP-001-A`: Die Temporal-State-Vergleiche unterscheiden sich deterministisch nach FAST-, MEDIUM- und SLOW-Horizont. *(untested)*

---

## Temporal attention

### RQ-CNS-110

**Frage:** Entsteht ein aufgabenspezifischer zeitlicher Engpass bei zwei aufeinanderfolgenden Zielen?

**Status:** open
**Relevanz:** Attentional blink / RSVP analogue; An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks

**Hypothesen:**
- `H-CNS-110-A`: Die T2-Leistung bedingt auf korrektem T1 variiert mit dem Abstand und wird durch T1-Anforderung verändert. *(untested)*

**Literatur:**
- `SRC-CNS-BLINK`: Jane E. Raymond and Kimron L. Shapiro and Karen M. Arnell et al. (1992)

---

## Timescales and recurrence

### RQ-CNS-114

**Frage:** Welche kausalen Beiträge leisten Rekurrenz und schnelle/langsame Zustände bei gleichen Trainings- und Rechenbudgets?

**Status:** open
**Relevanz:** Factorial recurrence and timescale ablation; Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness

**Hypothesen:**
- `H-CNS-114-A`: Gezielte Zeitkonstanten- und Rekurrenzablationen verändern Holdout-Leistung über reine Aktivitäts- oder Ressourcendifferenzen hinaus. *(untested)*

**Literatur:**
- `SRC-CNS-LSNN`: Guillaume Bellec and others et al. (2018)

---

## Visual Resource Allocation

### RQ-MSBA-E03

**Frage:** Kann sich eine nutzungsabhaengige visuelle ROI/Foveation ohne hart kodierte Zielregion entwickeln?

**Status:** in_progress
**Relevanz:** Trennt adaptive visuelle Ressourcenlenkung von fest programmierten Zentrum- oder Vollbildstrategien.

**Aktuelle Antwort:**

> Die adaptive Referenz erzielt 144/144 Treffer bei 144 modellierten Kosteneinheiten; volle Bilder ebenfalls 144/144 bei 2.304 Einheiten. Fixed-Center 39/144, Random 10/144. Referenzcode wählt die bekannte Ziel-ROI direkt; kein Nachweis entstehender Foveation.

*Konfidenz: low*

**Hypothesen:**
- `H-MSBA-E03-A`: Adaptive visuelle ROI-Allokation konzentriert Ressourcen auf aufgabenrelevante Regionen und verbessert Leistung pro Ressourceneinheit gegenueber einer zufaelligen ROI-Kontrolle. *(untested)*

---

## Working memory

### RQ-CNS-105

**Frage:** Trägt der neuronale Zustand die für Delayed-Match-to-Sample benötigte Information über eine reizfreie Verzögerung und Distraktoren?

**Status:** open
**Relevanz:** Delayed match-to-sample; Decoder learning and target leakage must be excluded; technical restore is not recall

**Hypothesen:**
- `H-CNS-105-A`: Holdout-DMTS-Leistung liegt bei vorab festgelegten Verzögerungen über gematchten No-Memory-Kontrollen und sinkt nach gezieltem Zustandsreset. *(untested)*

**Literatur:**
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

---

## World Model

### RQ-WM-001

**Frage:** Verbessert der adaptive Ein-Schritt-Prädiktor die Vorhersage gegenüber Persistenz- und gedächtnislosen Referenzen auf zurückgehaltenen Episoden?

**Status:** in_progress
**Relevanz:** Trennt technische Vorhersagegüte von kausalem Weltverständnis.

**Aktuelle Antwort:**

> Kein Zusatznutzen gegenüber frozen: adaptive und frozen haben je 0 mittleren Fehler bei 72 berichteten Vorhersagen; Persistenz 0,75694. Adaptive ist prequential (held_out=false); no_model hat null ausgewertete Vorhersagen.

*Konfidenz: low*

**Hypothesen:**
- `H-WM-001-A`: The adaptive transition predictor reduces held-out one-step prediction error relative to persistence and memoryless references without using future or hidden environment state. *(untested)*

---


> Pruefstatus: RQ/H- und EVID-Statuswerte geben den Registry-Inhalt wieder. Insbesondere historische supports/supported-Eintraege sind keine Bestaetigung einer Freigabe nach den heutigen Clean-Freeze- und Human-Review-Gates. Ein abgeschlossener Lauf ist DATA, nicht automatisch akzeptierte Evidenz.
