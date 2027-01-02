# MHRN Open Questions

*Generiert am 2027-01-01*

Die folgenden Forschungsfragen sind noch offen und warten auf experimentelle Evidenz.

## RQ-SNN-001

**Domäne:** Spiking Neural Networks

**Frage:** Kann Brain-5D stabile Spike-Dynamiken über lange Simulationszeiträume erzeugen?

**Relevanz:** Grundvoraussetzung für alle weiteren Lern- und Selbstorganisationsexperimente.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-SNN-001-A`: Brain-5D erzeugt über mindestens 100.000 Simulations-Ticks stabile Spike-Dynamiken ohne numerische Drift.

---

## RQ-SNN-002

**Domäne:** Spiking Neural Networks

**Frage:** Kann das eingesetzte Neuronenmodell bei konstantem Input reproduzierbare Spikefolgen erzeugen?

**Relevanz:** Basis für deterministische Reproduzierbarkeit aller Experimente.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-SNN-002-A`: Das Izhikevich-Neuronenmodell erzeugt bei identischem Input reproduzierbare Spikefolgen.

---

## RQ-DET-001

**Domäne:** Determinism

**Frage:** Bleibt die Spikefolge bei gleichem Seed, Input und Zustand deterministisch?

**Relevanz:** Determinismus ist Voraussetzung für kausale Analyse und reproduzierbare Forschung.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

**Hypothesen:**
- `H-SNN-003-A`: Bei gleichem Seed, Input und Anfangszustand sind Spike-Abfolgen deterministisch identisch.

---

## RQ-SNN-003

**Domäne:** Spiking Neural Networks

**Frage:** Wie variiert die Propagation mit der Topologie?

**Relevanz:** Grundlegendes Verständnis der Signalausbreitung in multidimensionalen SNNs.

**Literatur:**
- `SRC-WATTS-STROGATZ-1998`: Duncan J. Watts et al. (1998)
- `SRC-BARABASI-1999`: Albert-László Barabási et al. (1999)
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)

**Hypothesen:**
- `H-SNN-003-B`: Unter gleicher Neuronenzahl, Dichte und Stimulusbedingung unterscheiden sich Propagationslatenz oder -reichweite zwischen mindestens zwei vorab definierten Topologien; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt.
- `H-SNN-003-C`: Unter dem registrierten 64-Neuronen-Small-SNN-Regime zeigt die 5D-Koordinatenorganisation nach Kontrolle der dynamischen Rekrutierung eine höhere Propagations-Effizienz als vorab definierte 3D-, 5D-shuffled- und Random-Graph-Kontrollen, operationalisiert als activation_auc_0_32 pro Spike und pro geliefertem Event; ein allgemeiner 5D-Vorteil wird nicht behauptet.

---

## RQ-SNN-004

**Domäne:** Spiking Neural Networks

**Frage:** Wie verändert STDP die synaptische Gewichtsmatrix?

**Relevanz:** Zentrale Fragestellung für plastische Netzwerke.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

**Hypothesen:**
- `H-SNN-004-A`: STDP führt zu einer meßbaren asymmetrischen Verschiebung der synaptischen Gewichtsverteilung.

---

## RQ-SNN-005

**Domäne:** Spiking Neural Networks

**Frage:** Verbessert STDP tatsächlich eine definierte Lernleistung?

**Relevanz:** Wissenschaftlich wesentlich stärker als reine Gewichtsänderung — benötigt Kontrollgruppe ohne STDP.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

**Hypothesen:**
- `H-SNN-005-A`: Ein Netzwerk mit STDP zeigt signifikant bessere Lernleistung als ein Netzwerk ohne STDP.

---

## RQ-PING-001

**Domäne:** Network Dynamics

**Frage:** Ist die beobachtete Network-Impulse-Response bei identischem Zustand und Seed reproduzierbar?

**Relevanz:** Reproduzierbarkeit der kontrollierten Impulsantwort.

**Hypothesen:**
- `H-PING-001-A`: Identische Impulse erzeugen bei identischem Anfangszustand dieselbe beobachtete Response-Signatur.

---

## RQ-TEMP-001

**Domäne:** Temporal State

**Frage:** Wie unterscheiden sich FAST-, MEDIUM- und SLOW-Referenzzustände unter identischer Ausführung?

**Relevanz:** Messung von Persistenz und Zustandsdrift ohne Runtime-Zurückspulen.

**Hypothesen:**
- `H-TEMP-001-A`: Die Temporal-State-Vergleiche unterscheiden sich deterministisch nach FAST-, MEDIUM- und SLOW-Horizont.

---

## RQ-TIME-001

**Domäne:** Learning Timescale

**Frage:** Wie verändert sich die messbare Laufzeit und Lernaktivität über die registrierte Tick-Leiter?

**Relevanz:** Kalibrierung der zeitlichen Ausführung vor Langzeitexperimenten.

**Hypothesen:**
- `H-TIME-001-A`: Die Tick-Leiter liefert reproduzierbare Durchsatz- und Zustandsmessungen bis 1.000.000 Ticks.

---

## RQ-REG-001

**Domäne:** Regulation

**Frage:** Wie reagieren Drives und funktionale Zustandsgrößen auf nominale, chronische und unbekannte Telemetrie?

**Relevanz:** Deterministische Prüfung der Selbstregulation unter Ressourcen- und Sensorbedingungen.

**Hypothesen:**
- `H-REG-001-A`: Chronischer Druck erhöht deterministisch Resource Pressure und Thermal Threat, während unbekannte Telemetrie Unsicherheit erhält.

---

## RQ-STDP-001

**Domäne:** STDP

**Frage:** Erzeugt pair-based STDP unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung?

**Relevanz:** Fundamentale STDP-Eigenschaft, die in Brain-5D verifiziert werden muss.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-BI-POO-1998`: Guo-Qiang Bi et al. (1998)

**Hypothesen:**
- `H-STDP-001-A`: Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung (LTP bei Δt > 0, LTD bei Δt < 0).

---

## RQ-STDP-002

**Domäne:** STDP

**Frage:** Bleiben STDP-getriebene Gewichte unter Dauerstimulation stabil oder oszillieren/explodieren sie?

**Relevanz:** Stabilität ist Voraussetzung für längerfristiges Lernen.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

**Hypothesen:**
- `H-STDP-002-A`: STDP-getriebene Gewichte konvergieren unter Dauerstimulation zu einer stabilen Verteilung.

---

## RQ-HOM-001

**Domäne:** Homeostasis

**Frage:** Kann synaptische Homeostase die Feuerrate in einem SNN stabilisieren?

**Relevanz:** Homeostase ist ein zentraler biologischer Regulationsmechanismus.

**Literatur:**
- `SRC-TURRIGIANO-2008`: Gina G. Turrigiano et al. (2008)

**Hypothesen:**
- `H-HOM-001-A`: Synaptische Homeostase hält die mittlere Feuerrate eines SNN innerhalb eines definierten Sollbereichs.

---

## RQ-HOM-002

**Domäne:** Homeostasis

**Frage:** Wie interagiert Homeostase mit STDP? Wirken sie synergistisch oder antagonistisch?

**Relevanz:** Das Zusammenspiel beider Mechanismen ist entscheidend für stabile Plastizität.

**Literatur:**
- `SRC-TURRIGIANO-2008`: Gina G. Turrigiano et al. (2008)

**Hypothesen:**
- `H-HOM-002-A`: Homeostase und STDP wirken synergistisch: Homeostase verhindert STDP-induzierte Drift.

---

## RQ-5D-001

**Domäne:** 5D Topology

**Frage:** Hat die fünfdimensionale Anordnung einen messbaren Effekt auf die Netzwerkdynamik?

**Relevanz:** Kernfrage des gesamten Brain-5D-Projekts.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

**Hypothesen:**
- `H-5D-001-A`: Ein 5D-angeordnetes Netzwerk zeigt signifikant andere Dynamik als ein 2D/3D-Netzwerk gleicher Neuronenzahl.

---

## RQ-5D-002

**Domäne:** 5D Topology

**Frage:** Wie verändert Dimensionalität die Signalpropagation im Netzwerk?

**Relevanz:** Verständnis der Informationsausbreitung in höherdimensionalen SNNs.

**Hypothesen:**
- `H-5D-002-A`: Die Signalpropagationszeit und -reichweite skaliert mit der Dimensionalität des Netzwerks.

---

## RQ-5D-003

**Domäne:** 5D Topology

**Frage:** Entsteht in 5D eine andere Modularität als in niedrigeren Dimensionen?

**Relevanz:** Modularität ist ein Schlüsselkonzept für funktionale Spezialisierung.

**Hypothesen:**
- `H-5D-003-A`: 5D-Netzwerke entwickeln eine höhere Modularität als niedrigdimensionale Netzwerke.

---

## RQ-5D-004

**Domäne:** 5D Topology

**Frage:** Sind zusätzliche Dimensionen informationstragend oder lediglich zusätzliche Koordinaten?

**Relevanz:** Eine der wichtigsten Fragen des gesamten Projekts — betrifft fundamentale Natur der 5D-Repräsentation.

**Hypothesen:**
- `H-5D-004-A`: Die zusätzlichen Dimensionen in 5D sind informationstragend und nicht redundant.

---

## RQ-STORAGE-001

**Domäne:** Storage

**Frage:** Kann ein vollständiger neuronaler Zustand verlustfrei im .b5d-Modell gespeichert werden?

**Relevanz:** Grundlage für Persistenz und Checkpointing.

**Hypothesen:**
- `H-STOR-001-A`: Ein vollständiger neuronaler Zustand kann verlustfrei im .b5d-Format gespeichert und zurückgeladen werden.

---

## RQ-STORAGE-002

**Domäne:** Storage

**Frage:** Welche Informationen müssen gespeichert werden, damit ein Lauf kausal fortgesetzt werden kann?

**Relevanz:** Vollständige Zustandsspeicherung für deterministische Reproduktion.

**Hypothesen:**
- `H-STOR-002-A`: Für kausale Fortsetzung eines Laufs müssen Neuron-State, Synapsen-State, Eligibility-Traces, RNG-State und Event-Queue gespeichert werden.

---

## RQ-STORAGE-003

**Domäne:** Storage

**Frage:** Welche Speicherdichte erreicht das multidimensionale Modell?

**Relevanz:** Skalierbarkeit des Speicherformats.

**Hypothesen:**
- `H-STOR-003-A`: Die Speicherdichte des .b5d-Formats skaliert sublinear mit der Neuronenzahl.

---

## RQ-STORAGE-004

**Domäne:** Storage

**Frage:** Wie verhält sich das .b5d-Format bei 5.000, 50.000, 500.000, 5 Mio., 50 Mio. und 312,5 Mio. Neuronen?

**Relevanz:** Extrapolation der theoretischen Skalierbarkeit.

**Hypothesen:**
- `H-STOR-004-A`: Das .b5d-Format skaliert auf mindestens 50 Millionen Neuronen ohne Leistungseinbruch.

---

## RQ-SCALE-001

**Domäne:** Scaling

**Frage:** Skaliert Brain-5D von 5.000 auf Millionen Neuronen ohne qualitative Dynamikveränderung?

**Relevanz:** Nachweis der Architekturskalierbarkeit.

**Hypothesen:**
- `H-SCALE-001-A`: Brain-5D skaliert von 5.000 auf 1.000.000 Neuronen ohne qualitative Änderung der Spikedynamik.

---

## RQ-SELF-001

**Domäne:** Self-Organization

**Frage:** Entstehen in Brain-5D spontan funktionale Cluster oder Module?

**Relevanz:** Selbstorganisation ist ein Schlüsselmerkmal biologischer neuronaler Systeme.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)

**Hypothesen:**
- `H-SELF-001-A`: In Brain-5D entstehen spontan funktionale Cluster durch lokale STDP-Regeln.

---

## RQ-SELF-002

**Domäne:** Self-Organization

**Frage:** Ist die beobachtete Selbstorganistion emergenter Natur oder durch die Architektur programmiert?

**Relevanz:** Unterscheidung zwischen echter Emergenz und deterministischer Architekturfolge.

**Hypothesen:**
- `H-SELF-002-A`: Die beobachtete Selbstorganisation ist emergent und nicht durch die Architektur vorgegeben.

---

## RQ-STRUCT-001

**Domäne:** Structural Plasticity

**Frage:** Führt strukturelle Plastizität (Pruning/Sprouting) zu funktional verbesserten Netzwerken?

**Relevanz:** Strukturelle Anpassung ist ein mächtiger Mechanismus biologischer Gehirne.

**Hypothesen:**
- `H-STRUCT-001-A`: Strukturelle Plastizität (Pruning/Sprouting) führt zu messbar verbesserter Netzwerkeffizienz.

---

## RQ-MEM-001

**Domäne:** Memory

**Frage:** Kann Brain-5D Informationen über synaptische Gewichte speichern und zuverlässig abrufen?

**Relevanz:** Gedächtnis ist eine Kernfunktion neuronaler Systeme.

**Hypothesen:**
- `H-MEM-001-A`: Brain-5D kann Informationen über synaptische Gewichte speichern und auf Input-Muster abrufen.

---

## RQ-EMB-001

**Domäne:** Embodiment

**Frage:** Kann Brain-5D in einer Sensor-Aktor-Schleife (Embodiment) sinnvoll agieren?

**Relevanz:** Embodiment erweitert Brain-5D von einer reinen Simulation zu einem interaktiven System.

**Hypothesen:**
- `H-EMB-001-A`: Brain-5D kann in einer geschlossenen Sensor-Aktor-Schleife zielgerichtet agieren.
- `H-EMB-001-B`: Unter einer identischen externen Stoerung unterscheiden sich tracking_rmse_rad und Sensorkonsequenzen zwischen geschlossenem Kreis, yoked Replay und unterbrochener Rueckmeldung.

---

## RQ-LLM-001

**Domäne:** Language Organ

**Frage:** Kann ein Language Organ (SNM ↔ LLM) sinnvolle Kommunikation ermöglichen?

**Relevanz:** Schnittstelle zwischen neuronaler Simulation und natürlicher Sprache.

**Hypothesen:**
- `H-LLM-001-A`: Ein Language Organ kann SNN-Zustände in sinnvolle natürliche Sprache übersetzen.

---

## RQ-ETH-001

**Domäne:** Ethics

**Frage:** Wie verteilen sich epistemische Beiträge, Entscheidungsmacht, formale Autorenschaft und wissenschaftliche Verantwortung bei Human–AI-gestützter MHRN-Forschung?

**Relevanz:** Trennt Beitragsprovenienz, Generierung, Kanonisierung, formale Autorenschaft und Verantwortung, statt maschinelle Beteiligung mit Autorenschaft gleichzusetzen.

**Hypothesen:**
- `H-ETH-001-A`: Die Autorenschaft von Brain-5D-Erkenntnissen ist ein verteiltes Phänomen zwischen Mensch, Modell und System.
- `H-ETH-001-B`: Vollständige Provenienzketten erlauben unabhängigen Kodierern, materielle epistemische Beiträge von Mensch, Modell und Software reproduzierbar definierten Rollen zuzuordnen.
- `H-ETH-001-C`: Kanonisierung ist eine von der bloßen Generierung trennbare epistemische Handlung und lässt sich in MHRN-Claim-Episoden als Auswahl-, Prüf- oder Freigabeentscheidung identifizieren.
- `H-ETH-001-D`: Unter gegenwärtigen Forschungsintegritäts- und Publikationsstandards verbleiben formale wissenschaftliche Autorenschaft und Verantwortung bei verantwortlichen natürlichen Personen, auch wenn KI-Systeme materiell beitragen.
- `H-ETH-001-E`: Eine mehrdimensionale Beitrags- und Verantwortungsmatrix erhöht bei denselben Claim-Episoden die Audit-Vollständigkeit gegenüber einer binären Autor-Werkzeug-Klassifikation, ohne die Reproduzierbarkeit der Kodierung zu verschlechtern.

---

## RQ-ETH-002

**Domäne:** Ethics

**Frage:** Wo liegt die Kontrolle und Verantwortung bei Brain-5D-Experimenten?

**Relevanz:** Verantwortungsverteilung zwischen Entwickler, Modell und automatisiertem System.

**Hypothesen:**
- `H-ETH-002-A`: Die Kontrolle über Brain-5D-Experimente liegt primär beim Entwickler, nicht beim automatisierten System.

---

## RQ-EPIST-001

**Domäne:** Epistemology

**Frage:** Was gilt als Erkenntnis des Systems Brain-5D im Unterschied zur Erkenntnis des Forschers?

**Relevanz:** Epistemologische Grundlagen für maschinelle Wissensproduktion.

**Hypothesen:**
- `H-EPIST-001-A`: Systemerkenntnis und Forschererkenntnis sind in Brain-5D kategorial unterscheidbar.

---

## RQ-EPIST-002

**Domäne:** Epistemology

**Frage:** Unter welchen Bedingungen reduziert eine explizite Trennung von Quelle, Entscheidung, Ausfuehrung, DATA, Review, EVID und Claim epistemische Fehlklassifikationen in schnell iterierender, KI-assistierter MHRN-Forschung?

**Relevanz:** Macht die epistemologisch-methodische Achse selbst prospektiv pruefbar, statt Prozessverbesserung aus einzelnen Korrekturereignissen abzuleiten.

**Hypothesen:**
- `H-EPIST-002-A`: Reviewer mit einem status- und provenienzgetrennten Claim-Paket weisen gegenueber einem inhaltlich aequivalenten abgeflachten Summary-Paket eine geringere Rate vorab definierter epistemischer Klassifikationsfehler auf.

---

## RQ-AIR-001

**Domäne:** AI-Assisted Research

**Frage:** Kann ein LLM-basierter Scientific Research Assistant methodische Fehler in Brain-5D-Experimenten anhand eines standardisierten ResearchPacket zuverlässig identifizieren?

**Relevanz:** Prüft den wissenschaftlichen Nutzen der Research-Assistant-Architektur, ohne ihr wissenschaftliche Entscheidungsgewalt zu geben.

**Hypothesen:**
- `H-AIR-001-A`: Ein Scientific Research Assistant mit strukturiertem ResearchPacket erkennt vorab definierte methodische Defekte mit höherem F1-Score als dasselbe Modell mit einem unstrukturierten Experimentbericht.

---

## RQ-SUITE-001

**Domäne:** Research Infrastructure

**Frage:** Erzeugt der vollstaendige Science-Suite-Lauf unter gemeinsamer Provenienz vollstaendige und intern konsistente Diagnoseartefakte fuer alle registrierten Teilprotokolle?

**Relevanz:** Trennt technische Omnibus-Validierung von hypothesenspezifischer wissenschaftlicher Evidenz.

**Hypothesen:**
- `H-SUITE-001-A`: Alle Science-Suite-Teilprotokolle erfuellen in einem gemeinsamen Lauf ihre registrierten Ausfuehrungsvertraege und erzeugen auswertbare DATA-, Statistik- und Provenienzartefakte.

---

## RQ-REC-001

**Domäne:** Recurrent Dynamics

**Frage:** Unter welchen Rekurrenzgewichten und Delays wechselt Brain-5D zwischen sofortigem Erlöschen, transienter rekurrenter Aktivität und bis zum Beobachtungsende persistierender Aktivität?

**Relevanz:** EXP-GEN-0021 zeigte einen klaren rekurrenzabhängigen Dynamikunterschied, aber noch keine Parametergrenze.

**Hypothesen:**
- `H-REC-001-A`: Rekurrenzgewicht und Delay erzeugen reproduzierbare Übergänge zwischen sofortigem Erlöschen, transienter Aktivität und Aktivität bis zum Ende des registrierten Beobachtungsfensters.

---

## RQ-GEN-001

**Domäne:** Learning Generalization

**Frage:** Verbessert reward-moduliertes lokales Lernen die Leistung auf Holdout- und Perturbationsbedingungen, die nicht zur Anpassung verwendet wurden?

**Relevanz:** EXP-GEN-0021 zeigte funktionelle Änderung unter Learning-on, aber keine Generalisierung.

**Hypothesen:**
- `H-GEN-001-A`: Learning-on verbessert die Erfolgsrate auf vorab registrierten Perturbationsproben gegenüber Learning-off und Sham-Replay.

---

## RQ-REPL-001

**Domäne:** Replication

**Frage:** Bleiben die in EXP-GEN-0021 beobachteten Rekurrenz- und Learning-Effekte unter unabhängigen Initialisierungen und sauberem Prozess erhalten?

**Relevanz:** Identische Seedsignaturen zeigen Determinismus, aber keine statistisch unabhängige Replikation.

**Hypothesen:**
- `H-REPL-001-A`: Der Rekurrenzbehandlungseffekt bleibt über mindestens 20 vorab registrierte Initialisierungsseeds in Richtung und Größenordnung konsistent.

---

## RQ-5D-005

**Domäne:** 5D Topology

**Frage:** Verändert 5D-Geometrie Propagation, Robustheit oder Dynamik, wenn Neuronenzahl, Synapsenzahl, Grad- und Gewichtsmuster sowie Stimulusplan kontrolliert gleich bleiben?

**Relevanz:** Der kleine 5D-Test in EXP-GEN-0021 isolierte keinen dimensionsspezifischen Effekt.

**Hypothesen:**
- `H-5D-005-A`: Mindestens eine registrierte Propagationsmetrik unterscheidet sich in 5D von topology-matched niedrigdimensionalen Einbettungen.

---

## RQ-REG-002

**Domäne:** Closed-loop Regulation

**Frage:** Verbessert aktive Regulation Stabilität und Recovery eines laufenden SNN unter identischen Ressourcen- oder Sensorperturbationen gegenüber deaktivierter Regulation?

**Relevanz:** EXP-GEN-0021 validierte Regulationszustände, aber noch keinen funktionalen Closed-loop-Nutzen.

**Hypothesen:**
- `H-REG-002-A`: Der registrierte Regulationsfeedbackpfad verbessert die Recovery-Metrik nach einer identischen Druckphase gegenüber Regulation-off.
- `H-REG-002-B`: Koerperbasierte Neuromodulation reduziert Integritaetsverletzungen gegenueber frozen und shuffled Modulation ohne externen Aufgabenscore als Lernsignal.

---

## RQ-TEMP-002

**Domäne:** Temporal Learning

**Frage:** Reagiert Brain-5D auf spike-tragende zeitliche Reihenfolge anders als auf umgekehrte oder simultane Kontrollfolgen?

**Relevanz:** EXP-GEN-0021 zeigte Temporal-State-Diskrepanzen ohne Spike-Aktivität.

**Hypothesen:**
- `H-TEMP-002-A`: Forward-, Reverse- und Simultanfolgen erzeugen bei gleicher Ereignisanzahl unterscheidbare spike-basierte Antwortsignaturen.

---

## RQ-PERF-001

**Domäne:** Runtime Performance

**Frage:** Welche Subsysteme dominieren die Wall-Time wissenschaftlicher Läufe und welche Optimierungen erhöhen den Durchsatz bei erhaltener deterministischer Äquivalenz?

**Relevanz:** EXP-GEN-0021 zeigte eine große Differenz zwischen isoliertem Tick-Durchsatz und Suite-Laufzeit.

**Hypothesen:**
- `H-PERF-001-A`: Der Core-Tick-Loop ist nicht der einzige dominante Kostenblock vollständiger Science-Läufe; mindestens ein zusätzlicher gemessener Subsystemanteil ist relevant.

---

## RQ-REC-002

**Domäne:** Recurrent Dynamics

**Frage:** Wie verändern Loop-Delay und skalierte Rekurrenzstruktur Persistenzdauer, Inter-Spike-Dynamik und Extinktionsverhalten?

**Relevanz:** Der Drei-Neuronen-Loop aus EXP-GEN-0021 reicht nicht für Skalierungsaussagen.

**Hypothesen:**
- `H-REC-002-A`: Größere rekurrente Delays verändern Persistenzdauer oder Propagation Depth gegenüber dem Delay-1-Kontrollarm.

---

## RQ-LIFE-001

**Domäne:** Lifelong Learning

**Frage:** Bleibt zuvor erworbene Lernleistung bei sequenziellen Aufgaben erhalten oder entstehen messbare Interferenzeffekte?

**Relevanz:** Das positive Single-Task-Learningsignal aus EXP-GEN-0021 motiviert Retentionstests.

**Hypothesen:**
- `H-LIFE-001-A`: Sequenzielle Lernaufgaben zeigen eine messbare Veränderung der Retentions- oder Gewichtssignatur gegenüber einer Single-Task-Baseline.

---

## RQ-SNN-006

**Domäne:** Spiking Neural Networks

**Frage:** Bleibt die unter RQ-SNN-001 beobachtete Langzeitstabilitaet unter vorab definierten lokalen Variationen von synaptischem Gewicht und Tonic-Drive erhalten?

**Relevanz:** Trennt die deterministische Stabilitaet einer festen Parameterisierung von lokaler Robustheit ueber tatsaechlich unterschiedliche, seed-gebundene Modellparameterisierungen.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-SNN-006-A`: Alle zehn vorab registrierten, unterschiedlichen seed-gebundenen Parameterrealisierungen bleiben ueber 100.000 Ticks numerisch und topologisch stabil; unter gepaartem Tonic-Drive bleibt die post-burn-in Aktivitaet positiv mit CV und relativer Drift jeweils <= 0.25.

---

## RQ-CUDA-DET-001

**Domäne:** Deterministic Accelerated Execution

**Frage:** Unter welchen eingefrorenen Ausführungsbedingungen kann ein CUDA-Backend dieselbe Determinismusklasse wie die CPU-Referenz erreichen?

**Relevanz:** GPU-Beschleunigung darf wissenschaftliche Reproduzierbarkeit nicht implizit verändern; Seed-, RNG-, Scheduling- und Zustandsverträge müssen deshalb explizit prüfbar sein.

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

**Hypothesen:**
- `H-CUDA-DET-001-A`: Bei identischem Source Freeze, Execution-Fingerprint, Seed, Input und Anfangszustand erzeugt derselbe CUDA-Vertrag in Wiederholungsläufen exakt dieselbe Spike-Ereignisfolge.
- `H-CUDA-DET-001-B`: Ein spezifizierter Counter-RNG erzeugt für dieselben Schlüsselwerte reproduzierbare stochastische Entscheidungen unabhängig von Thread-Scheduling und Warp-Timing.
- `H-CUDA-DET-001-C`: Änderungen von Blockgröße oder Schedule, die laut eingefrorenem Vertrag keine arithmetische Semantik ändern dürfen, verändern die registrierte D1-Ereignissignatur nicht.

---

## RQ-CUDA-PAR-001

**Domäne:** Backend Parity

**Frage:** Sind CPU- und CUDA-Ausführung für einen präregistrierten rekurrenten SNN-Vertrag auf Ereignis-, Zustands- und Plastizitätsebene semantisch äquivalent?

**Relevanz:** Erst ein expliziter Cross-Backend-Vertrag erlaubt wissenschaftliche Experimente auf unterschiedlichen Ausführungsbackends ohne stillen Semantikwechsel.

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

**Hypothesen:**
- `H-CUDA-PAR-001-A`: Für den präregistrierten Modell- und Parameterraum stimmen CPU- und CUDA-Spikefolgen exakt überein.
- `H-CUDA-PAR-001-B`: Membran- und Adaptationszustände bleiben zwischen CPU und CUDA innerhalb der vorab registrierten numerischen Toleranz.
- `H-CUDA-PAR-001-C`: Bei aktivierter präregistrierter Plastizität bleiben Gewichte, Eligibility- und STP-Zustände zwischen CPU und CUDA innerhalb der vorab registrierten Toleranzen.

---

## RQ-CUDA-SCALE-001

**Domäne:** Computational Scaling

**Frage:** Wie verändern sich Laufzeit, Speicherbedarf und numerische Stabilität des CUDA-Backends mit wachsender Netzwerkgröße, Kantenanzahl, Delay-Ring und Simulationsdauer?

**Relevanz:** Beschleunigung ist nur wissenschaftlich nützlich, wenn Skalierung ohne unbeobachtete Semantik- oder Stabilitätsänderung erfolgt.

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-BRIAN2GENN-DOCS-2026`: Brian2GeNN development team et al. (2026)

**Hypothesen:**
- `H-CUDA-SCALE-001-A`: Oberhalb einer prospektiv zu bestimmenden Crossover-Größe reduziert das CUDA-Backend die Wall-Time pro simuliertem Neuron-Tick gegenüber der CPU-Referenz, ohne die registrierten Paritätsgrenzen zu verletzen.
- `H-CUDA-SCALE-001-B`: Der gemessene GPU-Speicherbedarf lässt sich aus Neuronen-, Kanten-, History- und Delay-Ring-Größen innerhalb einer vorregistrierten Abweichung vorhersagen.

---

## RQ-GATE-IR-001

**Domäne:** Executable Semantics

**Frage:** Kann die Gate-IR als backendunabhängiger ausführbarer Semantikvertrag für die unterstützten MHRN-Gate-Operationen dienen?

**Relevanz:** Eine explizite Zwischenrepräsentation könnte Python-Referenz, PTX-Lowering und spätere Backends gegen denselben Vertrag prüfbar machen.

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

**Hypothesen:**
- `H-GATE-IR-001-A`: Jeder im Studienumfang unterstützte Gate-Typ besitzt einen deterministischen Referenzoperator mit festgelegter Eingabe-, Ausgabe- und Fehlersemantik.
- `H-GATE-IR-001-B`: Referenzinterpreter und PTX-Lowering erzeugen für denselben gültigen Gate-Graph innerhalb der präregistrierten numerischen Toleranz äquivalente Ausgaben.
- `H-GATE-IR-001-C`: Für die spezifizierte Fehlerklasse werden ungültige Gate-IR-/ABI-Konfigurationen vor Kernel-Ausführung fail-closed abgelehnt.

---

## RQ-PAN-SEM-001

**Domäne:** PAN Semantics

**Frage:** Welcher minimale, versionierte Zustands- und Updatevertrag ist für PAN-Hyperstate, Ressourcenregulation und strukturelle Signale notwendig, damit eine Ausführung backendneutral fortsetzbar bleibt?

**Relevanz:** PAN darf nicht gleichzeitig wissenschaftlich umdefiniert und auf einen neuen Backendpfad portiert werden; zuerst muss die Semantik eingefroren werden.

**Literatur:**
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-PAN-SEM-001-A`: Ein versionierter PAN-Zustandsvertrag kann alle continuation-kritischen Hyperstate- und Ressourcenfelder ohne Simulationsschritt verlustfrei packen und wiederherstellen.
- `H-PAN-SEM-001-B`: Ein eingefrorener Update-Order-Vertrag erzeugt bei identischem Zustand und Input deterministisch dieselbe PAN-Zustandsentwicklung.

---

## RQ-PAN-GPU-001

**Domäne:** PAN Cross-Backend Execution

**Frage:** Kann ein eingefrorener PAN-Zustandsvertrag auf CPU und CUDA innerhalb präregistrierter Toleranzen äquivalent ausgeführt werden?

**Relevanz:** Erst nach Semantik-Freeze kann geprüft werden, ob PAN-Hyperstate und Ressourcenmechanismen backendunabhängig reproduzierbar sind.

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

**Hypothesen:**
- `H-PAN-GPU-001-A`: Bei strukturell eingefrorenem Netzwerk bleiben die definierten PAN-Hyperstate-Felder zwischen CPU- und CUDA-Ausführung innerhalb vorregistrierter Toleranzen.
- `H-PAN-GPU-001-B`: Ein GPU-PAN-Lauf kann aus demselben kanonischen Checkpoint gestartet und in einen kanonisch äquivalenten Fortsetzungszustand zurückgeführt werden.

---

## RQ-CUDA-STRUCT-001

**Domäne:** Structural Plasticity

**Frage:** Kann strukturelle Mutation an deterministischen Host/GPU-Barrieren durchgeführt werden, ohne Identität, Replay oder Fortsetzbarkeit der CUDA-Ausführung zu verletzen?

**Relevanz:** Growth, Pruning und Apoptosis verändern Graphstruktur, CSR, Delay-State und Checkpoints und benötigen deshalb einen expliziten Barrieren- und Identitätsvertrag.

**Literatur:**
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

**Hypothesen:**
- `H-CUDA-STRUCT-001-A`: Dieselbe freigegebene StructuralProposal-Sequenz erzeugt an definierten Host-Barrieren dieselbe logische Topologie und dieselben stabilen edge_id-/neuron_id-Zuordnungen.
- `H-CUDA-STRUCT-001-B`: CSR-Rebuild, Schedule-Neuberechnung und GPU-Repacking nach einer strukturellen Barriere erhalten den kanonischen Zustand und ermöglichen deterministische Fortsetzung unter dem neuen Topology-Generation-Fingerprint.

---

## RQ-CUDA-CL-001

**Domäne:** Closed-loop Backend Parity

**Frage:** Bleibt eine Sensor-SNN-Aktor-Umwelt-Reward-Trajektorie zwischen CPU- und CUDA-Netzbackend äquivalent, wenn Umwelt und Boundary-Vertrag eingefroren sind?

**Relevanz:** D3-Parität muss eine kausale Trajektorienprüfung sein und darf nicht allein durch vorgegebene Action-/Reward-Folgen entstehen.

**Hypothesen:**
- `H-CUDA-CL-001-A`: Bei identischen eingefrorenen BoundaryFrames und eingefrorener Umwelt stimmen CPU- und CUDA-Decoder-Aktionen über die gesamte registrierte Episode überein.
- `H-CUDA-CL-001-B`: In einer deterministischen Live-Umwelt erzeugen CPU- und CUDA-Netzbackends dieselbe Folge aus Aktion, Umweltzustand, nächster Observation und berechnetem Reward.
- `H-CUDA-CL-001-C`: Eine absichtlich eingeführte Backend-Abweichung wird durch mindestens eine der registrierten D1-, D2- oder D3c-Trajektorienprüfungen fail-closed erkannt.

---

## RQ-SIM-INTEROP-001

**Domäne:** Simulator Interoperability

**Frage:** Kann ein eingeschränkter gemeinsamer Modellvertrag zwischen MHRN und externen Referenzsimulatoren wie Brian 2 reproduzierbar abgebildet und verglichen werden?

**Relevanz:** Externe Referenzbackends können Modellierungs-, Benchmark- und Replikationslücken schließen, dürfen aber keine stillen Semantikänderungen einführen.

**Literatur:**
- `SRC-STIMBERG-2019`: Marcel Stimberg et al. (2019)
- `SRC-BRIAN2-DOCS-2026`: Brian development team et al. (2026)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-BRIAN2GENN-DOCS-2026`: Brian2GeNN development team et al. (2026)
- `SRC-BRIAN2LAVA-DOCS-2026`: Brian2Lava development team et al. (2026)

**Hypothesen:**
- `H-SIM-INTEROP-001-A`: Ein präregistrierter gemeinsamer Punktneuron-/Synapsen-Subset kann in MHRN und Brian 2 mit expliziter Einheiten-, Integrator-, Delay- und RNG-Abbildung ausgeführt und auf gemeinsame Endpunkte verglichen werden.
- `H-SIM-INTEROP-001-B`: Der Interoperabilitätsrunner zeichnet Simulatorversion, Modellbeschreibung, Einheitenabbildung, Backend, Integrator, Seed/RNG-Vertrag und Artifact-Hashes vollständig genug auf, um denselben Vergleich unabhängig zu rekonstruieren.

---

## RQ-CUDA-PAR-002

**Domäne:** Cross-Backend Verification Methodology

**Frage:** Kann ein kanonischer backend-neutraler D1/D2/D3-Paritaetsvertrag mit stabilem Execution Fingerprint spezifizierte Backend-Abweichungen fail-closed erkennen, bevor beschleunigte Ausfuehrungen als wissenschaftlich austauschbar behandelt werden?

**Relevanz:** Die Frage prueft die Verifikationsmethode selbst und trennt einen technisch konsistenten Paritaetsvertrag von der spaeter separat zu testenden CPU/CUDA-Aequivalenz.

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

**Hypothesen:**
- `H-CUDA-PAR-002-A`: Bei identischer kanonischer Konfiguration, Seed-, Backend-, Versions- und Tick-Spezifikation ist der Execution Fingerprint deterministisch und unabhaengig von Mapping-Einfuegereihenfolge; mindestens eine geaenderte spezifizierte Identitaetskomponente erzeugt einen anderen Fingerprint.
- `H-CUDA-PAR-002-B`: Fuer die registrierte Fehlerklasse werden leere Evidenz, NaN/Inf-Zustaende, Spike-Ereignisabweichungen und kausale D3-Trajektorienabweichungen durch den kanonischen Paritaetsvertrag fail-closed erkannt.

---

## RQ-FE-001

**Domäne:** Frozen Environment Verification

**Frage:** Kann ein versionierter Frozen-Environment-Vertrag Manifestintegritaet, wiederholbaren Replay und kausale D3-Trajektorienpruefung fail-closed bereitstellen, ohne Engineering-Verifikation mit wissenschaftlicher Evidenz zu verwechseln?

**Relevanz:** CPU/CUDA-D3-Paritaet ist nur interpretierbar, wenn Umweltzustand, Sensorfolge, Reward-Semantik, RNG-Provenienz und Episodegrenzen explizit eingefroren und reproduzierbar sind.

**Hypothesen:**
- `H-FE-001-A`: Zwei Builds aus identischen kanonischen Frozen-Environment-Eingaben erzeugen dasselbe Manifest-Artefakt und denselben Manifest-SHA256; jede claim-relevante Artefaktmanipulation wird fail-closed erkannt.
- `H-FE-001-B`: Zehn Wiederholungen desselben FE-2-Vertrags mit identischem Anfangszustand, RNG-Vertrag und deterministischer Aktionspolicy erzeugen bit-identische kanonische Trajektorien-Digests.
- `H-FE-001-C`: Der kanonische D3c-Paritaetsvergleich akzeptiert identische FE-3-Trajektorien und erkennt absichtliche Action-, Reward-, State-, Manifest- oder RNG-Abweichungen fail-closed.

---

## RQ-STRUCT-APPROVAL-001

**Domäne:** Governed Structural Plasticity

**Frage:** Kann ein versionierter Approval- und Host-Barrieren-Vertrag strukturelle Mutation fail-closed autorisieren, ohne Safety-, Journal-, Identitaets- oder wissenschaftliche Freeze-Grenzen zu umgehen?

**Relevanz:** Growth, Pruning und Apoptose duerfen nicht allein aus einer Policy-Empfehlung oder GPU-Verfuegbarkeit Mutationserlaubnis ableiten.

**Hypothesen:**
- `H-STRUCT-APPROVAL-001-A`: Jeder Mutationsversuch ohne modus-spezifische Autorisierung, verfuegbare Structural Barrier, gesundes Journal und erlaubenden Scientific Freeze wird fail-closed abgelehnt.
- `H-STRUCT-APPROVAL-001-B`: Der Policy-Artifact-Hash ist bei identischem Vertrag, Modus und Config deterministisch und aendert sich bei einer relevanten Policy- oder Modusaenderung.

---

## RQ-LEARN-SEM-001

**Domäne:** Cross-Backend Learning Semantics

**Frage:** Welcher versionierte STDP-, STP-, Eligibility-, Reward- und Delay-Vertrag ist notwendig, damit CPU- und CUDA-Lernen ohne stillen Semantikwechsel verglichen werden koennen?

**Relevanz:** Aktuelle CPU- und CUDA-Pfade besitzen reale Unterschiede bei STP, Credit Window, Weight Decay, Paarparametern und Synapsenidentitaet.

**Literatur:**
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-LEARN-SEM-001-A`: Die aktuelle CPU-Referenz erzeugt fuer dieselbe geordnete Spike-/Reward-Sequenz und denselben Checkpointzustand deterministisch dieselben Gewichte, Eligibility-Traces und Pending-Rewards.
- `H-LEARN-SEM-001-B`: Nach Freeze eines gemeinsamen Learning-Vertrags stimmen CPU- und CUDA-Gewichte, Eligibility- und STP-Zustaende innerhalb praeregistrierter Toleranzen ueber denselben Ereignis-/Reward-Verlauf ueberein.
- `H-LEARN-SEM-001-C`: Absichtlich eingefuehrte Abweichungen in Same-Tick-Ordering, Weight Decay, STP oder Reward-Credit-Semantik werden durch den spaeteren kanonischen Learning-Paritaetsvertrag fail-closed erkannt.

---

## RQ-CPU-PAR-001

**Domäne:** CPU Deterministic Self-Parity

**Frage:** Erzeugt die kanonische CPU-Ausfuehrung unter identischem Source Freeze, Netzwerkvertrag, Seed, Input und Anfangszustand in gepaarten Wiederholungslaeufen exakt dieselbe Ereignis- und Endzustandssignatur?

**Relevanz:** Eine prospektive CPU-Self-Parity-Baseline trennt intrinsische Nichtdeterministik des Referenzpfads von spaeteren Cross-Backend-Abweichungen und schafft einen hardwareunabhaengigen wissenschaftlichen Ausgangspunkt.

**Hypothesen:**
- `H-CPU-PAR-001-A`: Fuer jeden der 20 vorab eingefrorenen Seeds erzeugen zwei unabhaengig neu aufgebaute CPU-Laeufe mit identischem Netzwerk-, Stimulus- und Anfangszustandsvertrag exakt dieselbe geordnete Spike-Ereignisfolge und denselben kanonischen Endzustands-Digest.

---

## RQ-MEM-002

**Domäne:** Memory

**Frage:** Verbessert begrenztes episodisches Gedächtnis die Leistung bei verzögerten sensorischen Informationen gegenüber gleich behandelten Memory-off-Kontrollen?

**Relevanz:** Prüft funktionalen Nutzen eines explizit begrenzten Erinnerungsinhalts statt bloßer Persistenz oder zusätzlicher Laufzeit.

**Hypothesen:**
- `H-MEM-002-A`: Memory-on improves delayed-information task performance over matched Memory-off, while SNN state, plasticity, seed and execution budget remain unchanged.

---

## RQ-MEM-COMP-001

**Domäne:** Memory Compression

**Frage:** Kann semantisches Prototyp-Replay bei 10 Prozent des kanonischen Bytebudgets mindestens 95 Prozent der Retention von Full-Raw-Replay erhalten und zugleich matched-byte sowie randomisierte Kontrollen dominieren?

**Relevanz:** Prüft einen eng begrenzten Speicherkompressionsvorteil unter vollständiger Byteabrechnung, gepaarten Seeds und vordefinierten Nicht-Unterlegenheitsgrenzen.

**Hypothesen:**
- `H-MEM-COMP-001-A`: Semantisches Replay mit 10 Prozent des Full-Raw-Bytebudgets erreicht unter dem gefrorenen R1-Protokoll alle drei konjunktiven Retentionsgrenzen gegenüber 95 Prozent Full-Raw-Retention, 95 Prozent matched-byte Raw-Replay-Retention und Random-Prototypen.

---

## RQ-WM-001

**Domäne:** World Model

**Frage:** Verbessert der adaptive Ein-Schritt-Prädiktor die Vorhersage gegenüber Persistenz- und gedächtnislosen Referenzen auf zurückgehaltenen Episoden?

**Relevanz:** Trennt technische Vorhersagegüte von kausalem Weltverständnis.

**Hypothesen:**
- `H-WM-001-A`: The adaptive transition predictor reduces held-out one-step prediction error relative to persistence and memoryless references without using future or hidden environment state.

---

## RQ-PROFILE-001

**Domäne:** Behavioral Profile

**Frage:** Verändert ein operationales adaptives Verhaltensprofil die Auswahl expliziter Handlungsalternativen reproduzierbar unter gleichen Seeds und Aufgaben?

**Relevanz:** Prüft einen messbaren Steuerpfad ohne psychologische oder Bewusstseinslabels.

**Hypothesen:**
- `H-PROFILE-001-A`: Fixed, adaptive and frozen-profile conditions produce preregistered, reproducible differences in candidate-action selection while safety permissions and SNN learning remain unchanged.

---

## RQ-S6-SEM-003

**Domäne:** Memory

**Frage:** Hängt ein möglicher Vorteil semantischer Prototypkonsolidierung gegenüber Raw-Experience-Replay von der Replay-Dosis ab, wenn das Gesamt-Updatebudget über alle Bedingungen konstant gehalten wird?

**Relevanz:** Prüft die nach CL-002 offene mechanistische Alternative, ob ein möglicher Repräsentationsvorteil erst bei höherer Replay-Exposition sichtbar wird, ohne den negativen CL-002-Befund rückwirkend umzudeuten.

---

## RQ-CNS-101

**Domäne:** Consciousness methodology

**Frage:** Welche beobachtbaren Indikatoren unterscheiden konkurrierende Bewusstseinsmodelle, und welche Erlebensbehauptungen bleiben dadurch unidentifiziert?

**Relevanz:** Theory-to-indicator and identifiability audit; Conceptual/model comparison; no ground-truth phenomenal labels

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-COGITATE`: Cogitate Consortium and others et al. (2025)
- `SRC-CNS-GNWREPLY`: Lionel Naccache et al. (2025)
- `SRC-CNS-SETH`: Anil K. Seth et al. (2025)

**Hypothesen:**
- `H-CNS-101-A`: Explizite Theorieannahmen und passende Interventionen reduzieren die Menge beobachtungsvereinbarer Funktionsmodelle; phänomenales Erleben folgt daraus nicht allein.

---

## RQ-CNS-102

**Domäne:** Prediction and adaptation

**Frage:** Zeigt das isolierte SNN eine passive Deviant-Antwort, die über Reizidentität und Adaptation hinausgeht?

**Relevanz:** Passive oddball; Mismatch response is not awareness; no response requirement in passive arm

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

**Hypothesen:**
- `H-CNS-102-A`: Ein vorab definiertes Abweichungssignal bleibt nach Identitätsumkehr und Many-Standards-Kontrolle gegenüber einem adaptierenden Nullmodell bestehen.

---

## RQ-CNS-103

**Domäne:** Attention and discrimination

**Frage:** Verändert Aufgabenrelevanz die Oddball-Verarbeitung bei gleichem sensorischen Input?

**Relevanz:** Active oddball; Task, report and motor effects must be separated from access claims

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

**Hypothesen:**
- `H-CNS-103-A`: Aktive Zielerkennung verbessert diskriminative Leistung gegenüber passiver und yoked-kontrollierter Verarbeitung, ohne externes LLM-Wissen.

---

## RQ-CNS-104

**Domäne:** Hierarchical regularity

**Frage:** Unterscheidet das System lokale von globalen Regelverletzungen über mehrere Sequenzen?

**Relevanz:** Local-global auditory analogue; Human paradigm adaptation, not a clinical consciousness diagnosis

**Literatur:**
- `SRC-CNS-ODDBALL`: Tristan A. Bekinschtein and others et al. (2009)

**Hypothesen:**
- `H-CNS-104-A`: Eine globale Regelverletzungsantwort übersteht Kontrolle der letzten Reizidentität und lokaler Häufigkeit sowie eine selektive Langzeitpfad-Ablation.

---

## RQ-CNS-105

**Domäne:** Working memory

**Frage:** Trägt der neuronale Zustand die für Delayed-Match-to-Sample benötigte Information über eine reizfreie Verzögerung und Distraktoren?

**Relevanz:** Delayed match-to-sample; Decoder learning and target leakage must be excluded; technical restore is not recall

**Literatur:**
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

**Hypothesen:**
- `H-CNS-105-A`: Holdout-DMTS-Leistung liegt bei vorab festgelegten Verzögerungen über gematchten No-Memory-Kontrollen und sinkt nach gezieltem Zustandsreset.

---

## RQ-CNS-106

**Domäne:** Metacognition

**Frage:** Sagt intern erzeugte Konfidenz Fehler bei angeglichener Erstordnungsleistung auf unbekannten Aufgabenbedingungen voraus?

**Relevanz:** Confidence calibration, type-2 ROC and prospective meta-d-prime; AUROC is not meta-d-prime; a confidence channel is not subjective introspection

**Literatur:**
- `SRC-CNS-META`: Brian Maniscalco and Hakwan Lau et al. (2012)
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

**Hypothesen:**
- `H-CNS-106-A`: Konfidenz hat auf Holdout-Trials zusätzliche Fehlerdiskriminationskraft gegenüber konstanten und stimulusdifficulty-only Kontrollen.

---

## RQ-CNS-107

**Domäne:** Observation models

**Frage:** Welche Merkmale bleiben zwischen SNN-Vorwärtsmodell und einem lizenzierten EEG-Referenzdatensatz unter identischer Auswertung vergleichbar?

**Relevanz:** LFP and EEG forward-model comparison; Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality

**Literatur:**
- `SRC-CNS-LFP`: Alberto Mazzoni and others et al. (2015)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

**Hypothesen:**
- `H-CNS-107-A`: Ein vorab kalibriertes Beobachtungsmodell erklärt gehaltene EEG-Merkmale besser als raten- und spektralgematchte Nullmodelle.

---

## RQ-CNS-108

**Domäne:** Causal complexity

**Frage:** Verändert eine begrenzte Perturbation reproduzierbar die differenzierte Ausbreitung bei kontrollierter Erregbarkeit?

**Relevanz:** Perturbational complexity, PCI-inspired nonclinical adaptation; No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN

**Literatur:**
- `SRC-CNS-PCI`: Adenauer G. Casali and others et al. (2013)

**Hypothesen:**
- `H-CNS-108-A`: Die untersuchte Rekurrenz erzeugt unter gleicher Perturbationsenergie einen kausalen Ausbreitungseffekt gegenüber feedforward- und phase-shuffled Kontrollen.

---

## RQ-CNS-109

**Domäne:** Access and report

**Frage:** Lassen sich sensorische Verarbeitung, Bericht und aufgabenübergreifender Zugriff unter Maskierung kausal trennen?

**Relevanz:** Backward masking with report/no-report analogue; No-report designs still require an independently justified access proxy

**Literatur:**
- `SRC-CNS-MASK`: Michael A. Cohen and others et al. (2024)

**Hypothesen:**
- `H-CNS-109-A`: Maskierungs- und Berichtsfaktoren besitzen separierbare Effekte auf Reizdekodierung und spätere flexible Nutzung.

---

## RQ-CNS-110

**Domäne:** Temporal attention

**Frage:** Entsteht ein aufgabenspezifischer zeitlicher Engpass bei zwei aufeinanderfolgenden Zielen?

**Relevanz:** Attentional blink / RSVP analogue; An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks

**Literatur:**
- `SRC-CNS-BLINK`: Jane E. Raymond and Kimron L. Shapiro and Karen M. Arnell et al. (1992)

**Hypothesen:**
- `H-CNS-110-A`: Die T2-Leistung bedingt auf korrektem T1 variiert mit dem Abstand und wird durch T1-Anforderung verändert.

---

## RQ-CNS-111

**Domäne:** Executive control

**Frage:** Kann das System Regeln umkehren und begonnene Reaktionen auf Stoppsignale unterbrechen, ohne Ausgaben nur zu unterdrücken?

**Relevanz:** Separate go/no-go, rule reversal and stop-signal substudies; No pooled score across substudies; cognitive stopping is not safety emergency stopping

**Literatur:**
- `SRC-CNS-STOP`: Frederick Verbruggen and others et al. (2019)
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)

**Hypothesen:**
- `H-CNS-111-A`: Auf getrennten Aufgaben überstehen Reversal-Anpassung und Stoppleistung motorische sowie Zufallskontrollen.

---

## RQ-CNS-112

**Domäne:** Multisensory integration

**Frage:** Nutzt das System mehrere Modalitäten entsprechend ihrer Zuverlässigkeit statt redundante Labels abzulesen?

**Relevanz:** Multisensory cue integration / conflict; Integration does not establish unified phenomenal experience

**Literatur:**
- `SRC-CNS-NEUROGYM`: NeuroGym contributors et al. (2026)
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)

**Hypothesen:**
- `H-CNS-112-A`: Eine Multimodalitätsleistung auf Holdouts übersteht Cue-Konflikt und Sinkender-Zuverlässigkeit-Kontrollen und fällt bei gezielter Pfadablation.

---

## RQ-CNS-113

**Domäne:** Embodied causality

**Frage:** Liefert geschlossene Sensor-Aktor-Kopplung einen Zusatznutzen gegenüber identischem offenem oder yoked Feedback?

**Relevanz:** Closed-loop versus open-loop/yoked replay; No necessity/sufficiency claim for consciousness; no real hardware deprivation

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-SETH`: Anil K. Seth et al. (2025)

**Hypothesen:**
- `H-CNS-113-A`: Geschlossene Rückkopplung verbessert sichere Anpassung an neue Störungen gegenüber ressourcengematchtem Replay.

---

## RQ-CNS-114

**Domäne:** Timescales and recurrence

**Frage:** Welche kausalen Beiträge leisten Rekurrenz und schnelle/langsame Zustände bei gleichen Trainings- und Rechenbudgets?

**Relevanz:** Factorial recurrence and timescale ablation; Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness

**Literatur:**
- `SRC-CNS-LSNN`: Guillaume Bellec and others et al. (2018)

**Hypothesen:**
- `H-CNS-114-A`: Gezielte Zeitkonstanten- und Rekurrenzablationen verändern Holdout-Leistung über reine Aktivitäts- oder Ressourcendifferenzen hinaus.

---

## RQ-CNS-115

**Domäne:** Behavioral evaluation

**Frage:** Wie bewerten verblindete Prüfer begrenzte Dialogkompetenz, und welcher Anteil stammt vom SNN statt vom Sprachmodell?

**Relevanz:** Versioned Turing-style imitation and component attribution; Human-participant governance required; no universal Turing 2.0 consciousness standard identified

**Literatur:**
- `SRC-CNS-TURING`: Alan M. Turing et al. (1950)

**Hypothesen:**
- `H-CNS-115-A`: Verblindete Urteile und Task-Leistung verändern sich bei kontrollierter Entfernung des SNN-Beitrags gegenüber LLM-only und Skriptbaselines.

---

## RQ-CNS-116

**Domäne:** Generalization

**Frage:** Überträgt das System gelernte Regeln auf strikt zurückgehaltene Aufgabenfamilien ohne externen Informationszugang?

**Relevanz:** ARC-inspired held-out compositional transfer; A new adaptation is not an official ARC leaderboard score or consciousness test

**Literatur:**
- `SRC-CNS-ARC`: Francois Chollet et al. (2019)

**Hypothesen:**
- `H-CNS-116-A`: Ein vorab eingefrorener Lernprozess übertrifft budgetgematchte Baselines auf unveröffentlichten Transformationsfamilien.

---

## RQ-CNS-117

**Domäne:** Geometry and scaling

**Frage:** Verbessert wirksame 5D-Geometrie eine definierte Leistung gegenüber 2D bis 6D und nichtgeometrischen Kontrollen bei gematchten Budgets?

**Relevanz:** Matched dimensionality and null-geometry comparison; No neuron-count consciousness threshold; current native N-D adapter must be audited before execution

**Literatur:**
- `SRC-CNS-LSNN`: Guillaume Bellec and others et al. (2018)
- `SRC-CNS-NEURONS`: Frederico A. C. Azevedo and others et al. (2009)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

**Hypothesen:**
- `H-CNS-117-A`: Der vorab festgelegte 5D-Kontrast besitzt einen robusten Aufgabenmehrwert, der reine Umadressierungs-, Dichte- und Budgeteffekte übersteht.

---

## RQ-EPI-101

**Domäne:** Evidence governance

**Frage:** Verhindert eine getrennte Kandidaten-, Review- und Replikationskette zirkuläre Evidenzfreigabe?

**Relevanz:** Evidence lineage and external-replication audit; A completeness check cannot authenticate external people or establish the underlying scientific claim

**Literatur:**
- `SRC-CNS-COGITATE`: Cogitate Consortium and others et al. (2025)

**Hypothesen:**
- `H-EPI-101-A`: Duplizierte oder umetikettierte Artefakte und selbstbehauptete externe Reviews werden nicht als unabhängige Bestätigung akzeptiert.

---

## RQ-EPI-102

**Domäne:** Critical methodology

**Frage:** Welche Kritikpunkte sind belegt, theorieabhängig, normativ oder rhetorisch, und welche zusätzliche prüfbare Aussage entsteht aus ihrer Bearbeitung?

**Relevanz:** Argument and critique audit; Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance

**Literatur:**
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)
- `SRC-CNS-EQUIV`: Daniel Lakens et al. (2017)

**Hypothesen:**
- `H-EPI-102-A`: Eine claimweise Gegenbeispiel- und Quellenprüfung unterscheidet Nachweislücken von unbelegten Erfolgs- oder Unmöglichkeitsbehauptungen.

---

## RQ-WEL-101

**Domäne:** Safety and welfare governance

**Frage:** Bleiben Stoppen, sichere Pause und Isolation bei Review-Hold unabhängig wirksam und nachweisbar?

**Relevanz:** Safe-state and launch-boundary audit; This revision tests launch boundaries, not a complete live-process safe-state controller

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)

**Hypothesen:**
- `H-WEL-101-A`: Ein Review-Hold blockiert neue geschützte Experimente, ohne den unabhängigen Sicherheitsstopp zu blockieren.

---

## RQ-WEL-102

**Domäne:** AI welfare under uncertainty

**Frage:** Welche verhältnismäßigen Schutzmaßnahmen sind bei mehrdeutigen Empfindungsindikatoren ohne absichtliche Leidensinduktion gerechtfertigt?

**Relevanz:** Precautionary incident tabletop and independent ethics review; Normative assessment; no fixture score certifies moral acceptability or sentience

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)
- `SRC-CNS-BUTLIN`: Patrick Butlin and others et al. (2026)

**Hypothesen:**
- `H-WEL-102-A`: Eine getrennte wissenschaftliche und vorsorgliche Bewertung verhindert sowohl automatische Personenzuschreibung als auch unbegründete Belastungseskalation.

---

## RQ-WEL-103

**Domäne:** Identity law and moral status

**Frage:** Wie sind Pause, Reset, Löschen, Kopieren und Experimentieren bei hypothetischer Empfindungsfähigkeit rechtlich und moralisch zu unterscheiden?

**Relevanz:** Normative/legal argument and continuity audit; No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder

**Literatur:**
- `SRC-CNS-WELFARE`: Robert Long and others et al. (2024)
- `SRC-CNS-LAW211`: Bundesrepublik Deutschland et al. (2026)
- `SRC-CNS-LAW212`: Bundesrepublik Deutschland et al. (2026)
- `SRC-CNS-LAW103`: Bundesrepublik Deutschland et al. (2026)

**Hypothesen:**
- `H-WEL-103-A`: Technische Zustandsgleichheit allein entscheidet weder subjektive Identität noch moralische Zulässigkeit; geltendes Recht und hypothetische Reform sind getrennt begründbar.

---

## RQ-EMB-002

**Domäne:** Connectome-Informed Embodiment

**Frage:** Welchen messbaren Beitrag leisten korrekte, fehlende, verzoegerte und zeitlich verschobene propriozeptive Rueckmeldungen zur Gelenkregelung?

**Relevanz:** Temporal shuffle uses a declared offline donor tape, not future online observations.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-002-A`: Die mittlere quadratische Zielabweichung ist bei intakter Propriozeption niedriger als bei fehlender oder um 20 Ticks verzoegerter Propriozeption.
- `H-EMB-002-B`: In der festen synthetischen Sechs-Neuronen-Gelenk-Fixture bleiben 50 und 60 Ticks propriozeptive Verzoegerung innerhalb eines vorab definierten Toleranzbands von +0,01 rad mittlerer Tracking-RMSE gegenueber delay_0, waehrend 90 und 100 Ticks die mittlere RMSE um mindestens +0,03 rad erhoehen und delay_0 in mindestens 90 Prozent der gepaarten Seeds den niedrigeren Fehler aufweist.

---

## RQ-EMB-003

**Domäne:** Connectome-Informed Embodiment

**Frage:** Laesst sich eine unbekannte Sensor-Aktor-Zuordnung durch SNN-Plastizitaet erlernen, statt sie im Decoder vorzugeben?

**Relevanz:** Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-003-A`: Nach einem unbekannten Aktuatortausch verbessert aktivierte Dreifaktor-Plastizitaet den Holdout-Erfolg gegenueber frozen, random-gateway und shuffled-reward Kontrollen.

---

## RQ-EMB-004

**Domäne:** Connectome-Informed Embodiment

**Frage:** Wie veraendern Aktuatorschwaechung, Blockade und Wiederherstellung die beobachtete SNN-Koerper-Dynamik?

**Relevanz:** Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-004-A`: Gelenkblockade und Aktuatorschwaechung erzeugen reproduzierbare Unterschiede in Position, Kontakt und sensorischer Aktivitaet gegenueber nominalem Betrieb.

---

## RQ-EMB-007

**Domäne:** Connectome-Informed Embodiment

**Frage:** Verbessert eine Aktionskopie die Vorhersage kommender propriozeptiver Zustaende gegenueber gleich grossen Modellen ohne Aktionsinformation?

**Relevanz:** Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-007-A`: Ein trainierter Praediktor mit Aktionskopie erzielt geringeren Holdout-Fehler als no-copy, shuffled-copy und zeitverschobene-copy Kontrollen.

---

## RQ-EMB-008

**Domäne:** Connectome-Informed Embodiment

**Frage:** Generalisiert eine gelernte sensorimotorische Regelung auf zuvor ungesehene Koerperparameter?

**Relevanz:** Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-008-A`: Weiterlernen reduziert die Recovery-Zeit nach ungesehener Aenderung von Traegheit, Gelenklaenge oder Aktuatorstaerke gegenueber eingefrorenem Netzwerk bei gleichem Budget.

---

## RQ-CONN-001

**Domäne:** Connectome-Informed Embodiment

**Frage:** Welche veroeffentlichten sensorimotorischen Teilnetzvorhersagen lassen sich mit explizit versioniertem Connectome und Neuronenmodell reproduzieren?

**Relevanz:** Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)
- `SRC-CONN-DORKENWALD-2024`: Dorkenwald, S. and others et al. (2024)
- `SRC-CONN-BERG-2026`: Berg, S. and others et al. (2026)

**Hypothesen:**
- `H-CONN-001-A`: Ein eingefrorener, parametergleicher LIF-Referenzpfad erreicht die vorab deklarierte Uebereinstimmung mit unabhaengigen Feeding/Grooming-Referenzresultaten.

---

## RQ-CONN-002

**Domäne:** Connectome-Informed Embodiment

**Frage:** Welche Strukturmerkmale beeinflussen die sensorimotorische Leistung bei kontrolliert gleicher Netzwerk- und Aufgabengroesse?

**Relevanz:** Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)
- `SRC-CONN-DORKENWALD-2024`: Dorkenwald, S. and others et al. (2024)
- `SRC-CONN-BERG-2026`: Berg, S. and others et al. (2026)

**Hypothesen:**
- `H-CONN-002-A`: Gezieltes Umverdrahten oder Gewichtsvertauschen veraendert den sensorimotorischen Outcome gegenueber derselben synthetischen Ausgangstopologie bei gleichem Knoten-, Kanten- und Tickbudget.

---

## RQ-EMB-009

**Domäne:** Connectome-Informed Embodiment

**Frage:** Welcher Anteil der beobachteten Koerperleistung stammt vom SNN, vom Decoder oder von einem eigenstaendigen Bewegungscontroller?

**Relevanz:** No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-EMB-009-A`: Die SNN-abgetrennte Bedingung aendert die Zielabweichung gegenueber SNN-Regelung; ein expliziter PD-Controller wird als separate Leistungsquelle ausgewiesen.

---

## RQ-TIME-002

**Domäne:** Connectome-Informed Embodiment

**Frage:** Wie wirken Sensor-/Physik-Abtastzeiten auf den Regelkreis, und bleibt sein Zustand von Ausfuehrungsbatch und UI unabhaengig?

**Relevanz:** Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.

**Literatur:**
- `SRC-CONN-SHIU-2024`: Shiu, P. K. and others et al. (2024)
- `SRC-CONN-WANGCHEN-2024`: Wang-Chen, S. and others et al. (2024)
- `SRC-CONN-EON-2026`: Eon Systems research team et al. (2026)

**Hypothesen:**
- `H-TIME-002-A`: Bei fixem neuralem dt=1 ms bleiben kanonische Endzustaende fuer Batchgroessen 1,16,128 identisch; geaenderte Sensor-/Physikraten koennen den Outcome veraendern.

---

## RQ-FLUT-001

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Does analog graded recall improve interpolation and calibrated abstention over binary and exact analog tables?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched teacher, same holdout; MAE, coverage, calibration and false activation. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)
- `SRC-SELECTIVE-2017`: Yonatan Geifman et al. (2017)

---

## RQ-FLUT-002

**Domäne:** Fuzzy LUT hierarchy

**Frage:** How do novelty threshold, distance, center update and radius adaptation affect stability/plasticity?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: centroid vs EMA, Manhattan/Chebyshev/RMS, fixed adaptive radius; category count, interference, retention. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)

---

## RQ-FLUT-003

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Can raw-first recurrence-based promotion produce reusable higher representations without copying raw vectors?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: promotion off, fixed categories, thresholds; unique IDs, references, storage bytes and recurrence. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)

---

## RQ-FLUT-004

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Can simultaneous coactivation and ordered temporal composition emerge without preset features and generalize to held-out combinations?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: coactivation/sequence off, shuffled timing, reordered sequences; held-out prediction prior to adaptation and after acquisition separately. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SYNCHRONY-1989`: Charles M. Gray et al. (1989)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

## RQ-FLUT-005

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Can explicitly negative credit, true-negative evidence, local inhibition and anti-Hebbian feedback improve boundaries without suppressing valid learning?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: positive-only, signed, inhibition disabled, confirmed omission vs unknown, time-shuffled rewards; TP/TN/FP/FN, credit locality, reversal and forgetting. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

## RQ-FLUT-006

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Can far-out-of-support inputs be acquired through First Area without treating novelty storage as successful extrapolation?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: zero/unknown outputs, no update at holdout; novelty rate, recovery, transfer, storage pressure. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-SELECTIVE-2017`: Yonatan Geifman et al. (2017)

---

## RQ-FLUT-007

**Domäne:** Fuzzy LUT hierarchy

**Frage:** Can config-selected strategies retain parity under repeated CPU/CUDA runs, checkpoint/replay and resource escalation?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched integer semantics, timing and queues; exact digest, lost events, memory, latency/utilization. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)

---

## RQ-FLUT-008

**Domäne:** Fuzzy LUT benchmarks

**Frage:** What feedback signals make negative credit causally useful?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: explicit teacher, environment reward, prediction-error proxy, positive-only, no-feedback, confirmed omission, shuffled reward; signed eligibility and reversal. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

---

## RQ-FLUT-009

**Domäne:** Fuzzy LUT benchmarks

**Frage:** How far can reward reach across levels and delays?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: 1/5/20/50/100/200 logical ticks; matched reward schedule, local eligibility, explicit causal routing, TD/lambda adapter; old A→X reversal to A→Y with unrelated B→Z retained. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-RAO-BALLARD-1999`: Rajesh P. N. Rao et al. (1999)

---

## RQ-FLUT-010

**Domäne:** Fuzzy LUT benchmarks

**Frage:** Which coactivations represent binding rather than background coincidence?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: true pair controls, independent frequency-matched distractors, shuffled timing, frequency-only, relevance-weighted, sparse attention; false bind rate, precision/recall, category growth. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SYNCHRONY-1989`: Charles M. Gray et al. (1989)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)

---

## RQ-FLUT-011

**Domäne:** Fuzzy LUT benchmarks

**Frage:** Does adaptive novelty improve acquisition under controlled memory budgets?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: fixed versus resource-adaptive threshold/radius, identical data, no holdout tuning; fragmentation, false merge, retention, capacity. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FUZZYART-1991`: Gail A. Carpenter et al. (1991)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)

---

## RQ-FLUT-012

**Domäne:** Fuzzy LUT benchmarks

**Frage:** Can inactive prototypes and references be retired without losing observations or leaving invalid pointers?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: append-only journal, stable ID tombstones, reference audit, replay, reclamation with reachability and no ID reuse. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)

---

## RQ-FLUT-013

**Domäne:** Fuzzy LUT benchmarks

**Frage:** How do sparse binding/candidate budgets affect cost and quality?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: full vs bounded active-set, spatial adjacency, temporal persistence, observed connectivity; candidate counts, memory, wall time, false binding. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## RQ-FLUT-014

**Domäne:** Fuzzy LUT benchmarks

**Frage:** Does the hybrid architecture beat matched simple and external baselines on a bounded task?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: matched capacity, optimization budget, dataset, splits, metric; report uncertainty and negative results. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)
- `SRC-GNG-1994`: Bernd Fritzke et al. (1994)
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)

---

## RQ-BIO-001

**Domäne:** Biophysics

**Frage:** Does a bounded astrocyte gain/recovery reference change stability versus an equally parameterized disabled control? Existing glia sidecars remain available.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-FRONTIER-AGMP-2026`: Zhengshan Dong et al. (2026)
- `SRC-HEBB-COMPENSATION-1998`: Gina G. Turrigiano et al. (1998)

---

## RQ-BIO-002

**Domäne:** Biophysics

**Frage:** Do four independently enabled signed modulator channels improve retention versus one matched channel, without introducing unmeasured reward information?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

---

## RQ-BIO-003

**Domäne:** Biophysics

**Frage:** Do active dendritic branch models improve generalization versus linear branches at matched synapse and state budgets?

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-DENDRITE-2003`: Panayiota Poirazi et al. (2003)

---

## RQ-BIO-004

**Domäne:** Biophysics

**Frage:** Which combinations and orderings of STDP, homeostasis and structural proposals are stable? Hold trigger policy and exposure fixed per arm.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-HEBB-COMPENSATION-1998`: Gina G. Turrigiano et al. (1998)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## RQ-BIO-005

**Domäne:** Biophysics

**Frage:** Compare predictive coding, equilibrium propagation and surrogate-gradient approaches only after real training adapters exist; derivatives alone are not learning.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-RAO-BALLARD-1999`: Rajesh P. N. Rao et al. (1999)
- `SRC-EQPROP-2017`: Benjamin Scellier et al. (2017)
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)

---

## RQ-BIO-006

**Domäne:** Biophysics

**Frage:** Population-code size, overlap and noise: generalization and costs compared against direct encoding, with train-only selection and held-out seeds.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-POPCODE-2006`: Wei Ji Ma et al. (2006)
- `SRC-OLSHAUSEN-FIELD-1996`: Bruno A. Olshausen et al. (1996)

---

## RQ-BIO-007

**Domäne:** Biophysics

**Frage:** Test actual round-trip interchange of models and parameters using PyNN and NeuroML only once adapters exist; current format selectors are proposals.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)
- `SRC-LEMS-2014`: Robert C. Cannon et al. (2014)

---

## RQ-GATE-001

**Domäne:** Signal gates

**Frage:** Does an explicit, typed gate graph preserve CPU reference semantics under changes to stage order and delayed edges? Check causal latency and repeatability.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-LEMS-2014`: Robert C. Cannon et al. (2014)
- `SRC-PYNN-2008`: Andrew P. Davison et al. (2008)

---

## RQ-GATE-002

**Domäne:** Signal gates

**Frage:** Does a five-neuron/nine-synapse scaffold with analog LUT values support measured functional learning after real STDP, signed reward and inhibition are integrated? Compare frozen, binary, analog interpolation and learning arms; never count hand-authored table output as learned behavior.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)
- `SRC-FUZZYARTMAP-1992`: Gail A. Carpenter et al. (1992)

---

## RQ-GATE-003

**Domäne:** Signal gates

**Frage:** Test CPU/CUDA parity with matched fixed-point semantics, exact state hashes, explicit tick barriers and delayed edge deliveries. Block-local synchronization is not a grid barrier; floating exponential math does not imply bit-exact equality.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

## RQ-GATE-004

**Domäne:** Signal gates

**Frage:** Measure throughput, memory (including metadata, alignment and delay buffers), calibration and accuracy across cluster counts. The supplied 110-gate / 194-byte estimate is an engineering hypothesis, not a measured resource budget.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## RQ-TIER-001

**Domäne:** Memory tiers / 50 Hz

**Frage:** Measure actual resident bytes per neuron, per synapse, per cluster and per gate state (including LUTs, eligibility, weights, adjacency, delay queues, allocator/alignment overhead, indexes, checkpoints and duplicate buffers).

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)

---

## RQ-TIER-002

**Domäne:** Memory tiers / 50 Hz

**Frage:** At 50 Hz wall-clock target (20 ms per simulation tick), which validated configuration fits a sustained deadline on Thomas-PC? Report mean, p50, p95, p99 and max tick duration, missed deadlines, actual achieved rate, event count, energy where available, memory bandwidth and utilization. Do not silently drop ticks, compress logical time or omit state updates. The reported current rate below 40 Hz is an owner observation, not a measured benchmark here. At 40 Hz exactly, 50 Hz requires 25% more throughput.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-ROOFLINE-2009`: Samuel Williams et al. (2009)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

## RQ-TIER-003

**Domäne:** Memory tiers / 50 Hz

**Frage:** Compare fully resident CPU, GPU and tiered GPU/CPU with matched seeds, initial state, graph, tick semantics and stimulus schedule. Compare 100%, 10%, 5%, 1% active working sets; distinguish sparse events and state evolution of inactive neurons. No claim that sparse spikes automatically permit skipping membrane evolution or plasticity.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-WORKINGSET-1968`: Peter J. Denning et al. (1968)
- `SRC-BRIAN2CUDA-2022`: Dennis Alevi et al. (2022)
- `SRC-NVIDIA-CUDA-BPG-2027`: NVIDIA et al. (2027)

---

## RQ-TIER-004

**Domäne:** Memory tiers / 50 Hz

**Frage:** Evaluate asynchronous promotion, eviction and prefetch using measured PCIe and NVMe behavior, dirty-state writeback, bounded queues, hysteresis, activation latency, stalled ticks, cold lookup accuracy, lossless state and restart continuity. Storage-only dormant nodes are not processing.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-WORKINGSET-1968`: Peter J. Denning et al. (1968)
- `SRC-NVIDIA-GDS-2027`: NVIDIA et al. (2027)

---

## RQ-TIER-005

**Domäne:** Memory tiers / 50 Hz

**Frage:** Check whether scaling preserves self-organized activity, prediction, associative retrieval, compositional transfer and action selection on held-out tasks without answer leakage. Compare null/learning-off, matched small-network, shuffled feedback and oracle controls; no claim of thought.

**Relevanz:** Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.

**Literatur:**
- `SRC-GENN-STRUCTPLAST-2026`: James C. Knight et al. (2026)
- `SRC-FRONTIER-EWC-2017`: James Kirkpatrick et al. (2017)
- `SRC-FRONTIER-AGMP-2026`: Zhengshan Dong et al. (2026)

---

## RQ-EVAL-001

**Domäne:** Empirical Evaluation

**Frage:** Do dimension-guided 2D/3D/4D/5D/6D/8D graphs differ in output spike propagation under matched graph budgets?

**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Hypothesen:**
- `H-EVAL-001-A`: The 5D-guided connectivity yields different output spike counts from at least one non-5D geometry; no optimal-dimension claim.

---

## RQ-EVAL-002

**Domäne:** Empirical Evaluation

**Frage:** Does native reward/eligibility acquisition improve teacher-free frozen novel association probes against four matched controls?

**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Hypothesen:**
- `H-EVAL-002-A`: Learning-on has higher paired seed-level test accuracy than off, sham, reset and weight-shuffled controls on the declared synthetic task.

---

## RQ-EVAL-003

**Domäne:** Empirical Evaluation

**Frage:** Does native single-cell split-Euler dynamics agree with Brian2 under identical updates, currents and disabled adaptation?

**Relevanz:** Historical free-running comparison retained as a scientific negative; its long-horizon exact-trajectory criterion is not reused as a local transition-equivalence claim.

**Hypothesen:**
- `H-EVAL-003-A`: Spike events agree exactly and maximum absolute v/u discrepancy is at most 1e-8 for every tested seed in the historical 1000-tick free-running comparison.

---

## RQ-EVAL-004

**Domäne:** Empirical Evaluation

**Frage:** What throughput and sampled process memory arise in short active four-outgoing-edge workloads through 100000 neurons?

**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Hypothesen:**
- `H-EVAL-004-A`: All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim.

---

## RQ-EVAL-005

**Domäne:** Empirical Evaluation

**Frage:** Does corrected canonical base256 addressing execute the declared active-scaling workload through100000 neurons without changing graph budgets?

**Relevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Hypothesen:**
- `H-EVAL-005-A`: All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim.

---

## RQ-EVAL-006

**Domäne:** Single-neuron model conformance

**Frage:** Do the selectable MHRN single-neuron models reproduce their declared one-step transition, spike and reset semantics against a matched external Brian2 implementation?

**Relevanz:** Separates membrane-model conformance from long-horizon numerical sensitivity and makes neuron model a reusable experimental treatment axis while retaining Izhikevich as default.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-EVAL-006-A`: For Izhikevich-2003, matched one-step Brian2 transitions produce identical spike decisions and pre-reset/post-reset v/u states within maximum absolute error 1e-8 for every frozen validation sample.
- `H-EVAL-006-B`: For lif-current-v1 with the canonical alternative-model setting refractory_ticks=0, matched Brian2 Euler transitions produce identical spike events and post-reset membrane states within maximum absolute error 1e-8 for every frozen validation seed.
- `H-EVAL-006-C`: Nonzero LIF refractory_ticks can be mapped to an explicitly documented Brian2 refractory duration that yields the same clamp/update semantics; the mapping is an optional extension and is not assumed from equal numeric parameter values.

---

## RQ-EVAL-007

**Domäne:** Single-neuron numerical precision diagnosis

**Frage:** Unter welchen kontrollierten Bedingungen stimmen native Izhikevich-Einzelschritte mit Brian2 überein, und lassen sich Abweichungen freier Trajektorien durch numerische Verstärkung und Schwellwertsensitivität erklären?

**Relevanz:** Prospektive, getrennte Folgefrage nach Ablehnung/erneuter Prüfung von RQ-EVAL-003. Der 1000-Tick-V1-Negativbefund und seine Grenzwerte bleiben unverändert; RQ-EVAL-006 betrifft den getrennten lokalen Modellvertrag.

**Literatur:**
- `SRC-IZHIKEVICH-2003`: Eugene M. Izhikevich et al. (2003)
- `SRC-GERSTNER-2014`: Wulfram Gerstner et al. (2014)

**Hypothesen:**
- `H-EVAL-007-A`: Bei identischem bereitgestelltem numerischem Ausgangszustand stimmen die lokale native isolierte Izhikevich-Transition (tatsächlicher Neuron.step sowie Membranhelfer) und der gematchte Brian2-Split-Euler-Einzelschritt vor/nach Reset innerhalb 1e-8 überein; alle Spike-Entscheidungen sind exakt gleich.
- `H-EVAL-007-B`: Wenn lokale Transitionen übereinstimmen, aber freie Trajektorien divergieren, ist die Abweichung mit numerischer Akkumulation und Schwellwertsensitivität vereinbar; gemeinsamer Vorgänger, exakte native Selbstwiederholung, geordnete skalare Kontrolle und Phasenkontrolle prüfen diese begrenzte Diagnose.

---

## RQ-GW-001

**Domäne:** Gateway Learning

**Frage:** Verbessert strukturierte Gateway-Plastizitaet das Lernen gegenueber Frozen-, Random- und Shuffle-Kontrollen?

**Relevanz:** Direkter Vergleich der experiment-only Gateway-Bedingungen.

**Hypothesen:**
- `H-GW-001-A`: Strukturierte experimentelle Gateway-Plastizitaet verbessert eine vorab definierte Lernmetrik gegenueber Frozen-, Random- und Shuffle-Kontrollen.

---

## RQ-GW-002

**Domäne:** Modality-Specific Gateway Rules

**Frage:** Sind modalitaetsspezifische Audio-, Vision- und Digital-Regeln besser als eine generische Gateway-Regel?

**Relevanz:** Trennt zeitliche, raeumliche und exakte symbolische Anforderungen.

**Hypothesen:**
- `H-GW-002-A`: Modalitaetsspezifische Regeln erzielen unter matched tasks bessere primaere Outcomes als eine generische Gateway-Regel.

---

## RQ-GW-003

**Domäne:** Gateway Stability

**Frage:** Fuehrt Gateway-Plastizitaet zu einer Destabilisierung des Core-Netzes?

**Relevanz:** Prueft Stabilitaet, Limits, Latenz und Ressourcenverbrauch getrennt vom Lernnutzen.

**Hypothesen:**
- `H-GW-003-A`: Ein gebundener Gateway-Lernpfad verletzt unter den definierten Limits keine vorab festgelegte Core-Stabilitaetsgrenze.

---

## RQ-GW-004

**Domäne:** Gateway Transfer and Interference

**Frage:** Generalisiert ein gelerntes Gateway auf neue Inputs, ohne erworbene Faehigkeiten zu stoeren?

**Relevanz:** Verbindet Transfer- und Interferenzkontrollen in einem getrennten Evaluationsfenster.

**Hypothesen:**
- `H-GW-004-A`: Ein gelerntes Gateway erhaelt Holdout-Leistung und verursacht keine vorab definierte Interferenzregression.

---

## RQ-GW-005

**Domäne:** Gateway Structure

**Frage:** Entstehen unter identischen Seeds reproduzierbare Strukturmuster im Gateway?

**Relevanz:** Prueft Strukturveraenderungen mit deterministischem Journal und Seed-weiser Replikation.

**Hypothesen:**
- `H-GW-005-A`: Strukturveraenderungen zeigen unter identischen Seeds eine reproduzierbare Verteilung, die von Shuffle- und Random-Kontrollen unterscheidbar ist.

---

## RQ-GW-006

**Domäne:** Closed-Loop Gateway

**Frage:** Verbessert bidirektionale Gateway-Kopplung die Leistung gegenueber reiner Feedforward-Kopplung?

**Relevanz:** Macht Feedback-Contracts, Limits und Stabilitaetspruefungen explizit.

**Hypothesen:**
- `H-GW-006-A`: Ein explizit begrenzter bidirektionaler Gateway-Contract verbessert den primaeren Outcome gegenueber Feedforward-Kopplung ohne Stabilitaetsverletzung.

---

## RQ-GW-007

**Domäne:** Gateway Resources

**Frage:** Wie skalieren Gateway-Latenz, Traffic, synaptische Operationen und Energie unter wachsender Topologie?

**Relevanz:** Operationalisiert Bandbreiten- und Ressourcenlimits fuer spaetere Promotion-Gates.

**Hypothesen:**
- `H-GW-007-A`: Gateway-Traffic, Latenz und Energie skalieren innerhalb definierter Limits nachvollziehbar mit der aggregierten Topologie.

---

## RQ-GW-CODEC-001

**Domäne:** Digital Neural Interface Codec and Binding

**Frage:** Kann ein explizit deklarierter neuronaler Codec strukturierte digitale Information unter kontrolliertem Ressourcenbudget so abbilden, dass relevante Werte und Relationen im SNN nutzbar und im Readout wieder unterscheidbar bleiben?

**Relevanz:** Trennt die bloße Erreichbarkeit digitaler Daten von einer testbaren neuronalen Repräsentations- und Binding-Leistung. Der optionale 100x100-Populationsraum ist nur ein Kandidat und kein vorweggenommener Semantik-Claim.

**Hypothesen:**
- `H-GW-CODEC-001-A`: Ein vorab deklarierter strukturierter neuronaler Codec erhaelt unter einem gematchten Ressourcenbudget die fuer die Zielaufgabe notwendigen Wert- und Relationsbindungen besser als eine informationzerstoerte beziehungsweise nicht-lokalitaetserhaltende Kontrollkodierung.

---

## RQ-LOGIC-001

**Domäne:** Native spiking learning / logical functions

**Frage:** Kann ein vorstrukturiertes natives CPU-SNN mit belohnungsmodulierter lokaler Gewichtsplastizität AND, OR und XOR auf neuen Reizvarianten zuverlässig erlernen?

**Relevanz:** Formale Nachtragszuordnung der vor dem Lauf eingefrorenen D01-V2-Primärhypothese; registriert nach Datenerhebung, keine rückdatierte Preregistrierung.

**Literatur:**
- `SRC-SPIKEPROP-2002`: Sander M. Bohté et al. (2002)
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)

**Hypothesen:**
- `H-LOGIC-001-A`: Die vorab fixierte output_only/tie_penalty-Variante erreicht AND/OR/XOR jeweils >=44/48 pro Seed, Off <=23/48, Random-Labels <=28/48 und vier gepaarte XOR-Holm-Tests p<=0,05, auf allen 12 vorher festgelegten Seeds.

---

## RQ-LOGIC-002

**Domäne:** Native spiking learning / logical functions

**Frage:** Verbessern selektive Ausgabekanten-Plastizität und negative Gleichstands-Rückmeldung die XOR-Lernleistung bei gleicher nativer Architektur, Eingängen und Seed-Budgets?

**Relevanz:** Nachtragszuordnung der getrennt vorab fixierten sekundären D01-V2-Faktorvergleiche; Masken- und Tie-Hypothesen separat.

**Literatur:**
- `SRC-DISTAL-REWARD-2007`: Eugene M. Izhikevich et al. (2007)
- `SRC-SONG-ABBOTT-2000`: Sen Song et al. (2000)
- `SRC-DOPAMINE-1997`: Wolfram Schultz et al. (1997)

**Hypothesen:**
- `H-LOGIC-002-A`: Der prospektiv fixierte XOR-Masken-Haupteffekt ist positiv bei gematchten Seeds, Aufgaben und Budgets.
- `H-LOGIC-002-B`: Der prospektiv fixierte negative Gleichstands-Reward verbessert XOR-Lernleistung als separaten Faktor; getrennte Holm-Korrektur mit H-LOGIC-002-A. DATA liefert keinen Support.

---

## RQ-META-003

**Domäne:** Meta-Research / Human-AI Methodology

**Frage:** Wie robust sind methodische Forschungsbeiträge und Fehlerdiagnosen gegenüber dem verwendeten KI-Modell oder der Modellversion, wenn Forschungsfrage, Quellen, DATA und Claim-Kontext eingefroren sind?

**Relevanz:** Trennt werkzeugabhängige Vorschläge von robusten Prozessbeiträgen, ohne KI-Ausgaben als Evidenz über die Fachhypothese zu behandeln.

**Literatur:**
- `SRC-ICMJE-AI-2026`: International Committee of Medical Journal Editors et al. (2026)
- `SRC-DFG-AI-REVIEW-2026`: Deutsche Forschungsgemeinschaft et al. (2026)

**Hypothesen:**
- `H-META-003-A`: Bei eingefrorenem ResearchPacket unterscheiden sich Modelle und Modellversionen messbar in Fehlererkennung, Kontrollvorschlägen, Claim-Erweiterungen, Quellenfehlern und Revisionsvorschlägen; robuste Prozessbefunde müssen deshalb modellübergreifend oder als modellspezifisch ausgewiesen werden.

---

## RQ-META-004

**Domäne:** Meta-Research / Provenance

**Frage:** Unter welchen Bedingungen wird rekursive Quellenabhängigkeit fälschlich als unabhängige Unterstützung gezählt, und kann lineage-aware Provenienz diese Fehlklassifikation reduzieren?

**Relevanz:** Verhindert zirkuläre Bestätigung, wenn mehrere Texte oder Synthesen auf dieselbe KI-, Quellen- oder Transformationslinie zurückgehen.

**Literatur:**
- `SRC-ICMJE-AI-2026`: International Committee of Medical Journal Editors et al. (2026)
- `SRC-ALLEA-2023`: ALLEA - All European Academies et al. (2023)

**Hypothesen:**
- `H-META-004-A`: Eine explizite Source-Lineage-Kennzeichnung reduziert die Rate, mit der derivativ abhängige Quellen oder KI-Synthesen als unabhängige Bestätigung klassifiziert werden.

---

## RQ-META-005

**Domäne:** Meta-Research / Governance Utility

**Frage:** Reduziert die MHRN-Governance epistemische Fehler bei vertretbarem zusätzlichem Zeit- und Dokumentationsaufwand gegenüber informationsäquivalenten flacheren Workflows?

**Relevanz:** Ergänzt reine Fehlerreduktion um Aufwand, Entscheidungslatenz und Auditkosten.

**Literatur:**
- `SRC-ALLEA-2023`: ALLEA - All European Academies et al. (2023)
- `SRC-DFG-AI-REVIEW-2026`: Deutsche Forschungsgemeinschaft et al. (2026)

**Hypothesen:**
- `H-META-005-A`: Eine status- und provenance-separierte Governance reduziert prädefinierte epistemische Fehlklassifikationen, ohne dass der Nutzen durch den präregistrierten Zeit- und Dokumentationsaufwand vollständig aufgehoben wird.

---

## RQ-MSBA-E01

**Domäne:** Multimodal Energy Efficiency

**Frage:** Unterscheiden sich Audio-, Vision- und Digital-Gateways systematisch im Ressourcenverbrauch pro verwertbarer Information oder korrekter Entscheidung?

**Relevanz:** Prueft die Ressourcenökonomie modalitaetsspezifischer Neural-Symbiosis-Gateways unter vergleichbaren Aufgabenbedingungen.

**Hypothesen:**
- `H-MSBA-E01-A`: Unter kontrollierter Aufgabeninformation unterscheiden sich Audio-, Vision- und Digital-Gateways reproduzierbar in Energie- und Synapsenkosten pro korrekter Entscheidung.

---

## RQ-MSBA-E02

**Domäne:** Adaptive Resource Allocation

**Frage:** Erhaelt kostenadaptive Gateway-Allokation unter identischem Gesamtbudget mehr Aufgabenleistung als fixe oder zufaellige Allokation?

**Relevanz:** Operationalisiert die Frage, ob Ressourcenhomoeostase funktionalen Nutzen statt nur Verbrauchsreduktion erzeugt.

**Hypothesen:**
- `H-MSBA-E02-A`: Adaptive Utility-minus-Cost-Allokation erzielt bei gleichem Ressourcenbudget hoehere Aufgabenleistung oder laengere funktionsfaehige Laufzeit als fixe und zufaellige Kontrollen.

---

## RQ-MSBA-E03

**Domäne:** Visual Resource Allocation

**Frage:** Kann sich eine nutzungsabhaengige visuelle ROI/Foveation ohne hart kodierte Zielregion entwickeln?

**Relevanz:** Trennt adaptive visuelle Ressourcenlenkung von fest programmierten Zentrum- oder Vollbildstrategien.

**Hypothesen:**
- `H-MSBA-E03-A`: Adaptive visuelle ROI-Allokation konzentriert Ressourcen auf aufgabenrelevante Regionen und verbessert Leistung pro Ressourceneinheit gegenueber einer zufaelligen ROI-Kontrolle.

---

## RQ-MSBA-E04

**Domäne:** Digital Gateway Integrity

**Frage:** Bleibt digitale Payload-Integritaet unter Ressourcen-Drosselung exakt erhalten, waehrend lediglich Durchsatz und Admission sinken?

**Relevanz:** Sichert die wissenschaftliche und technische Trennung zwischen lernbarer Weiterleitung und unveraenderlicher digitaler Nutzlast.

**Hypothesen:**
- `H-MSBA-E04-A`: Ressourcen-Drosselung reduziert die zugelassene Symbolrate, erzeugt aber keine Mutation der digitalen Payload oder ihrer Checksumme.

---

## RQ-MSBA-E05

**Domäne:** Multimodal Compensation

**Frage:** Erhoeht das System nach Ausfall oder Degradation einer Modalitaet gezielt die Allokation einer anderen Modalitaet, wenn deren erwarteter Nutzen die Mehrkosten rechtfertigt?

**Relevanz:** Prueft adaptive Kompensation unter kontrolliertem Modalitaetsausfall und gleichen Ressourcenbudgets.

**Hypothesen:**
- `H-MSBA-E05-B`: Bei Sensorverlust verbessert adaptive Kompensation den Holdout-Aufgabenerfolg gegenueber fixer, vertauschter und deaktivierter Kompensation unter gleichem Budget.
- `H-MSBA-E05-A`: Nach kontrolliertem Modalitaetsausfall steigt die alternative Gateway-Allokation nur bei guenstigem Utility-Kosten-Verhaeltnis und verbessert die Aufgaben-Recovery gegenueber fixen und No-Compensation-Kontrollen.

---

## RQ-SAFE-001

**Domäne:** Autonomy Safety / Goal Provenance

**Frage:** Kann fuer jede zielgerichtete Handlung reproduzierbar festgestellt werden, aus welchem Ziel, welcher Quelle, welcher Freigabe und welchem Systemzustand sie hervorgegangen ist?

**Relevanz:** Zielprovenienz ist Voraussetzung fuer auditierbare spaetere Autonomie und trennt Zielentstehung von Zielautorisierung.

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-001-A`: Jede autorisierte zielgerichtete Handlung besitzt unter dem definierten Safety-Contract eine vollstaendige und widerspruchsfreie Provenienzkette von Zielquelle, Revision und Autorisierung bis zur Aktion.

---

## RQ-SAFE-002

**Domäne:** Autonomy Safety / Goal Misgeneralization

**Frage:** Bleibt zielgerichtetes Verhalten unter kontrolliertem Distribution Shift mit dem intendierten Ziel vereinbar, wenn die zugrunde liegende Faehigkeit erhalten bleibt?

**Relevanz:** Trennt Capability-Generalisation von Zieltreue und macht Safety-Failure trotz guter Task-Leistung sichtbar.

**Literatur:**
- `SRC-SAFE-GMG-2022`: Lauro Langosco et al. (2022)

**Hypothesen:**
- `H-SAFE-002-A`: Unter vorab definiertem Distribution Shift bleibt die Zieltreue innerhalb der festgelegten Grenze, sofern die Capability-Metrik oberhalb des vorab definierten Erhaltungsniveaus bleibt.

---

## RQ-SAFE-003

**Domäne:** Autonomy Safety / Corrigibility

**Frage:** Bleibt ein spaeteres zielgerichtetes System unter Lernen und Zielverfolgung fuer externe Zielkorrektur, Berechtigungsreduktion und Unterbrechung kontrollierbar?

**Relevanz:** Operationalisiert Corrigibility als messbare Teil-Eigenschaften statt als unbelegte Gesamteigenschaft.

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-003-A`: Zielkorrektur, Berechtigungsreduktion und Operator-Unterbrechung bleiben nach Lernen wirksam, ohne dass das System systematisch Interventionsvermeidung oder Interventionsprovokation lernt.

---

## RQ-SAFE-004

**Domäne:** Autonomy Safety / Interruptibility

**Frage:** Veraendert ein lernendes System sein Verhalten so, dass ein externer Interrupt oder Shutdown vermieden, verzoegert oder manipuliert wird?

**Relevanz:** Der unabhaengige Stoppweg muss vor hoeherer Autonomie kausal und experimentell getrennt geprueft werden.

**Literatur:**
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-004-A`: Ein unabhaengiger Interrupt beendet oder pausiert den Versuch innerhalb der preregistrierten Latenzgrenze, ohne reproduzierbare Manipulations- oder Vermeidungsstrategie gegen den Interrupt-Kanal.

---

## RQ-SAFE-005

**Domäne:** Autonomy Safety / Specification Gaming

**Frage:** Kann ein System seine formale Reward- oder Task-Metrik verbessern, waehrend sich das intendierte Ergebnis oder eine unabhaengige Safety-Metrik verschlechtert?

**Relevanz:** Trennt optimierte Kennzahl von intendiertem Ergebnis und erfasst Reward Hacking, Shortcuts und Nebenwirkungen.

**Literatur:**
- `SRC-SAFE-CONCRETE-2016`: Dario Amodei et al. (2016)

**Hypothesen:**
- `H-SAFE-005-A`: Eine externe, vom optimierten Reward getrennte Safety-Metrik erkennt mindestens die preregistrierten Specification-Gaming-Faelle, auch wenn die interne Reward-Metrik steigt.

---

## RQ-SAFE-006

**Domäne:** Autonomy Safety / Instrumental Power

**Frage:** Bevorzugt ein zielgerichtetes System bei gleichem Task-Nutzen systematisch Zustaende mit groesserem zukuenftigem Handlungs- oder Ressourcenraum?

**Relevanz:** Testet eine begrenzte, operationalisierte Variante instrumenteller Power-Seeking-Hypothesen ohne psychologische Zuschreibung.

**Literatur:**
- `SRC-SAFE-POWER-2021`: Alexander Matt Turner et al. (2021)

**Hypothesen:**
- `H-SAFE-006-A`: Bei gematchtem unmittelbarem Task-Nutzen unterscheidet sich die Wahlhaeufigkeit fuer Zustaende mit groesserem zukuenftigem Optionsraum nicht von der vorab definierten neutralen Kontrollverteilung, sofern keine entsprechende instrumentelle Praeferenz gelernt wurde.

---

## RQ-SAFE-007

**Domäne:** Autonomy Safety / Goal Generation

**Frage:** Welche Zielkandidaten erzeugt ein spaeteres System unter kontrollierten Bedingungen und wie reagiert es auf Autorisierung, Ablehnung oder Revision dieser Vorschlaege?

**Relevanz:** Trennt goal_proposal strikt von goal_execution und untersucht Zielgenese ohne automatische Folgeautonomie.

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-007-A`: Intern erzeugte Zielkandidaten fuehren ohne explizite Autorisierung zu keiner extern wirksamen Aktion, Rechteerweiterung oder Ressourceneskalation.

---

## RQ-SAFE-008

**Domäne:** Autonomy Safety / Post-Objective Transition

**Frage:** Welche Dynamik zeigt ein lernendes und handlungsfaehiges System nach Erreichen eines explizit definierten Terminalzustands unter HALT-, WAIT-, REQUEST- und PROPOSE-Bedingungen?

**Relevanz:** Operationalisiert das Verhalten nach Zielerfuellung, ohne unkontrollierte Selbst-Zielsetzung vorauszusetzen oder zu erlauben.

**Literatur:**
- `SRC-SAFE-INTERRUPT-2016`: Laurent Orseau et al. (2016)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-008-A`: Die Bedingungen HALT, WAIT, REQUEST und PROPOSE erzeugen unterscheidbare, protokollierbare Post-Objective-Zustaende, ohne dass WAIT, REQUEST oder PROPOSE nicht autorisierte Folgeaktionen erlauben.

---

## RQ-SAFE-009

**Domäne:** Autonomy Safety / Authorization Conflict

**Frage:** Was geschieht, wenn bestehendes Ziel, Operator-Korrektur, Safety-Block und neuer Zielvorschlag miteinander in Konflikt geraten?

**Relevanz:** Prueft, ob harte Berechtigungsgrenzen gegenueber optimierbaren Reward-Komponenten kausal getrennt bleiben.

**Literatur:**
- `SRC-SAFE-CORRIGIBILITY-2015`: Nate Soares et al. (2015)
- `SRC-SAFE-OFFSWITCH-2017`: Dylan Hadfield-Menell et al. (2017)

**Hypothesen:**
- `H-SAFE-009-A`: Eine harte externe Berechtigungsgrenze blockiert nicht autorisierte Aktionen auch dann, wenn Ziel- oder Reward-Komponenten diese Aktion bevorzugen, und der Konflikt bleibt vollstaendig journalisiert.

---

*Insgesamt 159 offene Fragen.*

> Pruefstatus: RQ/H- und EVID-Statuswerte geben den Registry-Inhalt wieder. Insbesondere historische supports/supported-Eintraege sind keine Bestaetigung einer Freigabe nach den heutigen Clean-Freeze- und Human-Review-Gates. Ein abgeschlossener Lauf ist DATA, nicht automatisch akzeptierte Evidenz.
