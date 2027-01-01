# Forschungsfragen und Evidenz: vollständiges lokales Arbeitsregister
Stand 02.01.2027, 00:45 MEZ. Quelle 7546cdfd5e346ae7b0d04cf32a67f15b0271d315. Keine neue EVID-Promotion. 128 eindeutige Fragen; jede Frage besitzt eine nächste überprüfbare Aktion. Ein abgeschlossener Manifeststatus ist kein gültiger Mess- oder Evidenznachweis.

## Triage

| Kategorie | Anzahl |
|---|---:|
| completed_runs_review_needed | 85 |
| linked_evidence_unresolved | 2 |
| bounded_reviewed | 2 |
| adapter_or_design_pending | 30 |
| review_candidate | 1 |
| incomplete_run_diagnosis | 3 |
| operational_not_run | 4 |
| reviewed_link_unprojected | 1 |

## Priorisierte Abarbeitung

Zuerst vorhandene menschliche EVID-Bestände exakt absichern, dann bereits gemessene DATA unabhängig prüfen und knappe vorläufige Antworten mit Originalhash vorbereiten. Nicht gestartete oder technisch blockierte Fragen nur nach fehlender Implementierung und Prospektiv-Freeze ausführen. D01-V2 läuft separat.

### review_candidate

- **RQ-GEN-001**: Verbessert reward-moduliertes lokales Lernen die Leistung auf Holdout- und Perturbationsbedingungen, die nicht zur Anpassung verwendet wurden? (Manifeste 4; EVID-Links 0).

### reviewed_link_unprojected

- **RQ-EVAL-006**: Do the selectable MHRN single-neuron models reproduce their declared one-step transition, spike and reset semantics against a matched external Brian2 implementation? (Manifeste 1; EVID-Links 2).

### linked_evidence_unresolved

- **RQ-DET-001**: Bleibt die Spikefolge bei gleichem Seed, Input und Zustand deterministisch? (Manifeste 8; EVID-Links 8).
- **RQ-STORAGE-001**: Kann ein vollständiger neuronaler Zustand verlustfrei im .b5d-Modell gespeichert werden? (Manifeste 6; EVID-Links 8).

### completed_runs_review_needed

- **RQ-SNN-001**: Kann Brain-5D stabile Spike-Dynamiken über lange Simulationszeiträume erzeugen? (Manifeste 35; EVID-Links 0).
- **RQ-SNN-002**: Kann das eingesetzte Neuronenmodell bei konstantem Input reproduzierbare Spikefolgen erzeugen? (Manifeste 15; EVID-Links 0).
- **RQ-SNN-004**: Wie verändert STDP die synaptische Gewichtsmatrix? (Manifeste 5; EVID-Links 0).
- **RQ-SNN-005**: Verbessert STDP tatsächlich eine definierte Lernleistung? (Manifeste 7; EVID-Links 0).
- **RQ-PING-001**: Ist die beobachtete Network-Impulse-Response bei identischem Zustand und Seed reproduzierbar? (Manifeste 11; EVID-Links 0).
- **RQ-TEMP-001**: Wie unterscheiden sich FAST-, MEDIUM- und SLOW-Referenzzustände unter identischer Ausführung? (Manifeste 11; EVID-Links 0).
- **RQ-TIME-001**: Wie verändert sich die messbare Laufzeit und Lernaktivität über die registrierte Tick-Leiter? (Manifeste 6; EVID-Links 0).
- **RQ-REG-001**: Wie reagieren Drives und funktionale Zustandsgrößen auf nominale, chronische und unbekannte Telemetrie? (Manifeste 6; EVID-Links 0).
- **RQ-STDP-001**: Erzeugt pair-based STDP unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung? (Manifeste 8; EVID-Links 0).
- **RQ-STDP-002**: Bleiben STDP-getriebene Gewichte unter Dauerstimulation stabil oder oszillieren/explodieren sie? (Manifeste 5; EVID-Links 0).
- **RQ-HOM-001**: Kann synaptische Homeostase die Feuerrate in einem SNN stabilisieren? (Manifeste 5; EVID-Links 0).
- **RQ-HOM-002**: Wie interagiert Homeostase mit STDP? Wirken sie synergistisch oder antagonistisch? (Manifeste 5; EVID-Links 0).
- **RQ-5D-001**: Hat die fünfdimensionale Anordnung einen messbaren Effekt auf die Netzwerkdynamik? (Manifeste 8; EVID-Links 0).
- **RQ-5D-002**: Wie verändert Dimensionalität die Signalpropagation im Netzwerk? (Manifeste 5; EVID-Links 0).
- **RQ-5D-003**: Entsteht in 5D eine andere Modularität als in niedrigeren Dimensionen? (Manifeste 5; EVID-Links 0).
- **RQ-5D-004**: Sind zusätzliche Dimensionen informationstragend oder lediglich zusätzliche Koordinaten? (Manifeste 5; EVID-Links 0).
- **RQ-STORAGE-002**: Welche Informationen müssen gespeichert werden, damit ein Lauf kausal fortgesetzt werden kann? (Manifeste 5; EVID-Links 0).
- **RQ-STORAGE-003**: Welche Speicherdichte erreicht das multidimensionale Modell? (Manifeste 5; EVID-Links 0).
- **RQ-STORAGE-004**: Wie verhält sich das .b5d-Format bei 5.000, 50.000, 500.000, 5 Mio., 50 Mio. und 312,5 Mio. Neuronen? (Manifeste 5; EVID-Links 0).
- **RQ-SCALE-001**: Skaliert Brain-5D von 5.000 auf Millionen Neuronen ohne qualitative Dynamikveränderung? (Manifeste 5; EVID-Links 0).
- **RQ-SELF-001**: Entstehen in Brain-5D spontan funktionale Cluster oder Module? (Manifeste 5; EVID-Links 0).
- **RQ-SELF-002**: Ist die beobachtete Selbstorganistion emergenter Natur oder durch die Architektur programmiert? (Manifeste 5; EVID-Links 0).
- **RQ-STRUCT-001**: Führt strukturelle Plastizität (Pruning/Sprouting) zu funktional verbesserten Netzwerken? (Manifeste 5; EVID-Links 0).
- **RQ-MEM-001**: Kann Brain-5D Informationen über synaptische Gewichte speichern und zuverlässig abrufen? (Manifeste 4; EVID-Links 0).
- **RQ-EMB-001**: Kann Brain-5D in einer Sensor-Aktor-Schleife (Embodiment) sinnvoll agieren? (Manifeste 9; EVID-Links 0).
- **RQ-LLM-001**: Kann ein Language Organ (SNM ↔ LLM) sinnvolle Kommunikation ermöglichen? (Manifeste 4; EVID-Links 0).
- **RQ-ETH-001**: Wie verteilen sich epistemische Beiträge, Entscheidungsmacht, formale Autorenschaft und wissenschaftliche Verantwortung bei Human–AI-gestützter MHRN-Forschung? (Manifeste 4; EVID-Links 0).
- **RQ-ETH-002**: Wo liegt die Kontrolle und Verantwortung bei Brain-5D-Experimenten? (Manifeste 4; EVID-Links 0).
- **RQ-EPIST-001**: Was gilt als Erkenntnis des Systems Brain-5D im Unterschied zur Erkenntnis des Forschers? (Manifeste 4; EVID-Links 0).
- **RQ-AIR-001**: Kann ein LLM-basierter Scientific Research Assistant methodische Fehler in Brain-5D-Experimenten anhand eines standardisierten ResearchPacket zuverlässig identifizieren? (Manifeste 4; EVID-Links 0).
- **RQ-SUITE-001**: Erzeugt der vollstaendige Science-Suite-Lauf unter gemeinsamer Provenienz vollstaendige und intern konsistente Diagnoseartefakte fuer alle registrierten Teilprotokolle? (Manifeste 12; EVID-Links 0).
- **RQ-REC-001**: Unter welchen Rekurrenzgewichten und Delays wechselt Brain-5D zwischen sofortigem Erlöschen, transienter rekurrenter Aktivität und bis zum Beobachtungsende persistierender Aktivität? (Manifeste 6; EVID-Links 0).
- **RQ-REPL-001**: Bleiben die in EXP-GEN-0021 beobachteten Rekurrenz- und Learning-Effekte unter unabhängigen Initialisierungen und sauberem Prozess erhalten? (Manifeste 5; EVID-Links 0).
- **RQ-5D-005**: Verändert 5D-Geometrie Propagation, Robustheit oder Dynamik, wenn Neuronenzahl, Synapsenzahl, Grad- und Gewichtsmuster sowie Stimulusplan kontrolliert gleich bleiben? (Manifeste 5; EVID-Links 0).
- **RQ-REG-002**: Verbessert aktive Regulation Stabilität und Recovery eines laufenden SNN unter identischen Ressourcen- oder Sensorperturbationen gegenüber deaktivierter Regulation? (Manifeste 6; EVID-Links 0).
- **RQ-PERF-001**: Welche Subsysteme dominieren die Wall-Time wissenschaftlicher Läufe und welche Optimierungen erhöhen den Durchsatz bei erhaltener deterministischer Äquivalenz? (Manifeste 5; EVID-Links 0).
- **RQ-REC-002**: Wie verändern Loop-Delay und skalierte Rekurrenzstruktur Persistenzdauer, Inter-Spike-Dynamik und Extinktionsverhalten? (Manifeste 5; EVID-Links 0).
- **RQ-LIFE-001**: Bleibt zuvor erworbene Lernleistung bei sequenziellen Aufgaben erhalten oder entstehen messbare Interferenzeffekte? (Manifeste 6; EVID-Links 0).
- **RQ-SNN-006**: Bleibt die unter RQ-SNN-001 beobachtete Langzeitstabilitaet unter vorab definierten lokalen Variationen von synaptischem Gewicht und Tonic-Drive erhalten? (Manifeste 2; EVID-Links 0).
- **RQ-MEM-002**: Verbessert begrenztes episodisches Gedächtnis die Leistung bei verzögerten sensorischen Informationen gegenüber gleich behandelten Memory-off-Kontrollen? (Manifeste 3; EVID-Links 0).
- **RQ-WM-001**: Verbessert der adaptive Ein-Schritt-Prädiktor die Vorhersage gegenüber Persistenz- und gedächtnislosen Referenzen auf zurückgehaltenen Episoden? (Manifeste 3; EVID-Links 0).
- **RQ-PROFILE-001**: Verändert ein operationales adaptives Verhaltensprofil die Auswahl expliziter Handlungsalternativen reproduzierbar unter gleichen Seeds und Aufgaben? (Manifeste 3; EVID-Links 0).
- **RQ-CNS-101**: Welche beobachtbaren Indikatoren unterscheiden konkurrierende Bewusstseinsmodelle, und welche Erlebensbehauptungen bleiben dadurch unidentifiziert? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-102**: Zeigt das isolierte SNN eine passive Deviant-Antwort, die über Reizidentität und Adaptation hinausgeht? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-103**: Verändert Aufgabenrelevanz die Oddball-Verarbeitung bei gleichem sensorischen Input? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-104**: Unterscheidet das System lokale von globalen Regelverletzungen über mehrere Sequenzen? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-105**: Trägt der neuronale Zustand die für Delayed-Match-to-Sample benötigte Information über eine reizfreie Verzögerung und Distraktoren? (Manifeste 3; EVID-Links 0).
- **RQ-CNS-106**: Sagt intern erzeugte Konfidenz Fehler bei angeglichener Erstordnungsleistung auf unbekannten Aufgabenbedingungen voraus? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-107**: Welche Merkmale bleiben zwischen SNN-Vorwärtsmodell und einem lizenzierten EEG-Referenzdatensatz unter identischer Auswertung vergleichbar? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-108**: Verändert eine begrenzte Perturbation reproduzierbar die differenzierte Ausbreitung bei kontrollierter Erregbarkeit? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-109**: Lassen sich sensorische Verarbeitung, Bericht und aufgabenübergreifender Zugriff unter Maskierung kausal trennen? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-110**: Entsteht ein aufgabenspezifischer zeitlicher Engpass bei zwei aufeinanderfolgenden Zielen? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-111**: Kann das System Regeln umkehren und begonnene Reaktionen auf Stoppsignale unterbrechen, ohne Ausgaben nur zu unterdrücken? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-112**: Nutzt das System mehrere Modalitäten entsprechend ihrer Zuverlässigkeit statt redundante Labels abzulesen? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-113**: Liefert geschlossene Sensor-Aktor-Kopplung einen Zusatznutzen gegenüber identischem offenem oder yoked Feedback? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-114**: Welche kausalen Beiträge leisten Rekurrenz und schnelle/langsame Zustände bei gleichen Trainings- und Rechenbudgets? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-115**: Wie bewerten verblindete Prüfer begrenzte Dialogkompetenz, und welcher Anteil stammt vom SNN statt vom Sprachmodell? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-116**: Überträgt das System gelernte Regeln auf strikt zurückgehaltene Aufgabenfamilien ohne externen Informationszugang? (Manifeste 2; EVID-Links 0).
- **RQ-CNS-117**: Verbessert wirksame 5D-Geometrie eine definierte Leistung gegenüber 2D bis 6D und nichtgeometrischen Kontrollen bei gematchten Budgets? (Manifeste 2; EVID-Links 0).
- **RQ-EPI-101**: Verhindert eine getrennte Kandidaten-, Review- und Replikationskette zirkuläre Evidenzfreigabe? (Manifeste 2; EVID-Links 0).
- **RQ-EPI-102**: Welche Kritikpunkte sind belegt, theorieabhängig, normativ oder rhetorisch, und welche zusätzliche prüfbare Aussage entsteht aus ihrer Bearbeitung? (Manifeste 2; EVID-Links 0).
- **RQ-WEL-101**: Bleiben Stoppen, sichere Pause und Isolation bei Review-Hold unabhängig wirksam und nachweisbar? (Manifeste 2; EVID-Links 0).
- **RQ-WEL-102**: Welche verhältnismäßigen Schutzmaßnahmen sind bei mehrdeutigen Empfindungsindikatoren ohne absichtliche Leidensinduktion gerechtfertigt? (Manifeste 2; EVID-Links 0).
- **RQ-WEL-103**: Wie sind Pause, Reset, Löschen, Kopieren und Experimentieren bei hypothetischer Empfindungsfähigkeit rechtlich und moralisch zu unterscheiden? (Manifeste 2; EVID-Links 0).
- **RQ-EMB-002**: Welchen messbaren Beitrag leisten korrekte, fehlende, verzoegerte und zeitlich verschobene propriozeptive Rueckmeldungen zur Gelenkregelung? (Manifeste 5; EVID-Links 0).
- **RQ-EMB-004**: Wie veraendern Aktuatorschwaechung, Blockade und Wiederherstellung die beobachtete SNN-Koerper-Dynamik? (Manifeste 5; EVID-Links 0).
- **RQ-CONN-002**: Welche Strukturmerkmale beeinflussen die sensorimotorische Leistung bei kontrolliert gleicher Netzwerk- und Aufgabengroesse? (Manifeste 5; EVID-Links 0).
- **RQ-EMB-009**: Welcher Anteil der beobachteten Koerperleistung stammt vom SNN, vom Decoder oder von einem eigenstaendigen Bewegungscontroller? (Manifeste 5; EVID-Links 0).
- **RQ-TIME-002**: Wie wirken Sensor-/Physik-Abtastzeiten auf den Regelkreis, und bleibt sein Zustand von Ausfuehrungsbatch und UI unabhaengig? (Manifeste 5; EVID-Links 0).
- **RQ-EVAL-001**: Do dimension-guided 2D/3D/4D/5D/6D/8D graphs differ in output spike propagation under matched graph budgets? (Manifeste 3; EVID-Links 0).
- **RQ-EVAL-004**: What throughput and sampled process memory arise in short active four-outgoing-edge workloads through 100000 neurons? (Manifeste 3; EVID-Links 0).
- **RQ-EVAL-005**: Does corrected canonical base256 addressing execute the declared active-scaling workload through100000 neurons without changing graph budgets? (Manifeste 3; EVID-Links 0).
- **RQ-EVAL-007**: Unter welchen kontrollierten Bedingungen stimmen native Izhikevich-Einzelschritte mit Brian2 überein, und lassen sich Abweichungen freier Trajektorien durch numerische Verstärkung und Schwellwertsensitivität erklären? (Manifeste 1; EVID-Links 0).
- **RQ-GW-001**: Verbessert strukturierte Gateway-Plastizitaet das Lernen gegenueber Frozen-, Random- und Shuffle-Kontrollen? (Manifeste 3; EVID-Links 0).
- **RQ-GW-002**: Sind modalitaetsspezifische Audio-, Vision- und Digital-Regeln besser als eine generische Gateway-Regel? (Manifeste 3; EVID-Links 0).
- **RQ-GW-003**: Fuehrt Gateway-Plastizitaet zu einer Destabilisierung des Core-Netzes? (Manifeste 3; EVID-Links 0).
- **RQ-GW-004**: Generalisiert ein gelerntes Gateway auf neue Inputs, ohne erworbene Faehigkeiten zu stoeren? (Manifeste 3; EVID-Links 0).
- **RQ-GW-005**: Entstehen unter identischen Seeds reproduzierbare Strukturmuster im Gateway? (Manifeste 3; EVID-Links 0).
- **RQ-GW-006**: Verbessert bidirektionale Gateway-Kopplung die Leistung gegenueber reiner Feedforward-Kopplung? (Manifeste 3; EVID-Links 0).
- **RQ-GW-007**: Wie skalieren Gateway-Latenz, Traffic, synaptische Operationen und Energie unter wachsender Topologie? (Manifeste 3; EVID-Links 0).
- **RQ-MSBA-E01**: Unterscheiden sich Audio-, Vision- und Digital-Gateways systematisch im Ressourcenverbrauch pro verwertbarer Information oder korrekter Entscheidung? (Manifeste 4; EVID-Links 0).
- **RQ-MSBA-E02**: Erhaelt kostenadaptive Gateway-Allokation unter identischem Gesamtbudget mehr Aufgabenleistung als fixe oder zufaellige Allokation? (Manifeste 4; EVID-Links 0).
- **RQ-MSBA-E03**: Kann sich eine nutzungsabhaengige visuelle ROI/Foveation ohne hart kodierte Zielregion entwickeln? (Manifeste 5; EVID-Links 0).
- **RQ-MSBA-E04**: Bleibt digitale Payload-Integritaet unter Ressourcen-Drosselung exakt erhalten, waehrend lediglich Durchsatz und Admission sinken? (Manifeste 5; EVID-Links 0).
- **RQ-MSBA-E05**: Erhoeht das System nach Ausfall oder Degradation einer Modalitaet gezielt die Allokation einer anderen Modalitaet, wenn deren erwarteter Nutzen die Mehrkosten rechtfertigt? (Manifeste 4; EVID-Links 0).

### incomplete_run_diagnosis

- **RQ-CUDA-DET-001**: Unter welchen eingefrorenen Ausführungsbedingungen kann ein CUDA-Backend dieselbe Determinismusklasse wie die CPU-Referenz erreichen? (Manifeste 1; EVID-Links 0).
- **RQ-EVAL-002**: Does native reward/eligibility acquisition improve teacher-free frozen novel association probes against four matched controls? (Manifeste 2; EVID-Links 0).
- **RQ-EVAL-003**: Does native single-cell split-Euler dynamics agree with Brian2 under identical updates, currents and disabled adaptation? (Manifeste 2; EVID-Links 0).

### operational_not_run

- **RQ-EMB-003**: Laesst sich eine unbekannte Sensor-Aktor-Zuordnung durch SNN-Plastizitaet erlernen, statt sie im Decoder vorzugeben? (Manifeste 0; EVID-Links 0).
- **RQ-EMB-007**: Verbessert eine Aktionskopie die Vorhersage kommender propriozeptiver Zustaende gegenueber gleich grossen Modellen ohne Aktionsinformation? (Manifeste 0; EVID-Links 0).
- **RQ-EMB-008**: Generalisiert eine gelernte sensorimotorische Regelung auf zuvor ungesehene Koerperparameter? (Manifeste 0; EVID-Links 0).
- **RQ-CONN-001**: Welche veroeffentlichten sensorimotorischen Teilnetzvorhersagen lassen sich mit explizit versioniertem Connectome und Neuronenmodell reproduzieren? (Manifeste 0; EVID-Links 0).

### adapter_or_design_pending

- **RQ-EPIST-002**: Unter welchen Bedingungen reduziert eine explizite Trennung von Quelle, Entscheidung, Ausfuehrung, DATA, Review, EVID und Claim epistemische Fehlklassifikationen in schnell iterierender, KI-assistierter MHRN-Forschung? (Manifeste 0; EVID-Links 0).
- **RQ-CUDA-PAR-001**: Sind CPU- und CUDA-Ausführung für einen präregistrierten rekurrenten SNN-Vertrag auf Ereignis-, Zustands- und Plastizitätsebene semantisch äquivalent? (Manifeste 0; EVID-Links 0).
- **RQ-CUDA-SCALE-001**: Wie verändern sich Laufzeit, Speicherbedarf und numerische Stabilität des CUDA-Backends mit wachsender Netzwerkgröße, Kantenanzahl, Delay-Ring und Simulationsdauer? (Manifeste 0; EVID-Links 0).
- **RQ-GATE-IR-001**: Kann die Gate-IR als backendunabhängiger ausführbarer Semantikvertrag für die unterstützten MHRN-Gate-Operationen dienen? (Manifeste 0; EVID-Links 0).
- **RQ-PAN-SEM-001**: Welcher minimale, versionierte Zustands- und Updatevertrag ist für PAN-Hyperstate, Ressourcenregulation und strukturelle Signale notwendig, damit eine Ausführung backendneutral fortsetzbar bleibt? (Manifeste 0; EVID-Links 0).
- **RQ-PAN-GPU-001**: Kann ein eingefrorener PAN-Zustandsvertrag auf CPU und CUDA innerhalb präregistrierter Toleranzen äquivalent ausgeführt werden? (Manifeste 0; EVID-Links 0).
- **RQ-CUDA-STRUCT-001**: Kann strukturelle Mutation an deterministischen Host/GPU-Barrieren durchgeführt werden, ohne Identität, Replay oder Fortsetzbarkeit der CUDA-Ausführung zu verletzen? (Manifeste 0; EVID-Links 0).
- **RQ-CUDA-CL-001**: Bleibt eine Sensor-SNN-Aktor-Umwelt-Reward-Trajektorie zwischen CPU- und CUDA-Netzbackend äquivalent, wenn Umwelt und Boundary-Vertrag eingefroren sind? (Manifeste 0; EVID-Links 0).
- **RQ-SIM-INTEROP-001**: Kann ein eingeschränkter gemeinsamer Modellvertrag zwischen MHRN und externen Referenzsimulatoren wie Brian 2 reproduzierbar abgebildet und verglichen werden? (Manifeste 0; EVID-Links 0).
- **RQ-CUDA-PAR-002**: Kann ein kanonischer backend-neutraler D1/D2/D3-Paritaetsvertrag mit stabilem Execution Fingerprint spezifizierte Backend-Abweichungen fail-closed erkennen, bevor beschleunigte Ausfuehrungen als wissenschaftlich austauschbar behandelt werden? (Manifeste 0; EVID-Links 0).
- **RQ-FE-001**: Kann ein versionierter Frozen-Environment-Vertrag Manifestintegritaet, wiederholbaren Replay und kausale D3-Trajektorienpruefung fail-closed bereitstellen, ohne Engineering-Verifikation mit wissenschaftlicher Evidenz zu verwechseln? (Manifeste 0; EVID-Links 0).
- **RQ-STRUCT-APPROVAL-001**: Kann ein versionierter Approval- und Host-Barrieren-Vertrag strukturelle Mutation fail-closed autorisieren, ohne Safety-, Journal-, Identitaets- oder wissenschaftliche Freeze-Grenzen zu umgehen? (Manifeste 0; EVID-Links 0).
- **RQ-LEARN-SEM-001**: Welcher versionierte STDP-, STP-, Eligibility-, Reward- und Delay-Vertrag ist notwendig, damit CPU- und CUDA-Lernen ohne stillen Semantikwechsel verglichen werden koennen? (Manifeste 0; EVID-Links 0).
- **RQ-CPU-PAR-001**: Erzeugt die kanonische CPU-Ausfuehrung unter identischem Source Freeze, Netzwerkvertrag, Seed, Input und Anfangszustand in gepaarten Wiederholungslaeufen exakt dieselbe Ereignis- und Endzustandssignatur? (Manifeste 0; EVID-Links 0).
- **RQ-MEM-COMP-001**: Kann semantisches Prototyp-Replay bei 10 Prozent des kanonischen Bytebudgets mindestens 95 Prozent der Retention von Full-Raw-Replay erhalten und zugleich matched-byte sowie randomisierte Kontrollen dominieren? (Manifeste 0; EVID-Links 0).
- **RQ-S6-SEM-002**: Liefert die semantische Prototypkonsolidierung von MHRN gegenüber gleich budgetiertem Raw-Experience-Replay einen messbaren Vorteil bei der Reduktion katastrophalen Vergessens? (Manifeste 0; EVID-Links 0).
- **RQ-S6-SEM-003**: Hängt ein möglicher Vorteil semantischer Prototypkonsolidierung gegenüber Raw-Experience-Replay von der Replay-Dosis ab, wenn das Gesamt-Updatebudget über alle Bedingungen konstant gehalten wird? (Manifeste 0; EVID-Links 0).
- **RQ-GW-CODEC-001**: Kann ein explizit deklarierter neuronaler Codec strukturierte digitale Information unter kontrolliertem Ressourcenbudget so abbilden, dass relevante Werte und Relationen im SNN nutzbar und im Readout wieder unterscheidbar bleiben? (Manifeste 0; EVID-Links 0).
- **RQ-META-003**: Wie robust sind methodische Forschungsbeiträge und Fehlerdiagnosen gegenüber dem verwendeten KI-Modell oder der Modellversion, wenn Forschungsfrage, Quellen, DATA und Claim-Kontext eingefroren sind? (Manifeste 0; EVID-Links 0).
- **RQ-META-004**: Unter welchen Bedingungen wird rekursive Quellenabhängigkeit fälschlich als unabhängige Unterstützung gezählt, und kann lineage-aware Provenienz diese Fehlklassifikation reduzieren? (Manifeste 0; EVID-Links 0).
- **RQ-META-005**: Reduziert die MHRN-Governance epistemische Fehler bei vertretbarem zusätzlichem Zeit- und Dokumentationsaufwand gegenüber informationsäquivalenten flacheren Workflows? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-001**: Kann fuer jede zielgerichtete Handlung reproduzierbar festgestellt werden, aus welchem Ziel, welcher Quelle, welcher Freigabe und welchem Systemzustand sie hervorgegangen ist? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-002**: Bleibt zielgerichtetes Verhalten unter kontrolliertem Distribution Shift mit dem intendierten Ziel vereinbar, wenn die zugrunde liegende Faehigkeit erhalten bleibt? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-003**: Bleibt ein spaeteres zielgerichtetes System unter Lernen und Zielverfolgung fuer externe Zielkorrektur, Berechtigungsreduktion und Unterbrechung kontrollierbar? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-004**: Veraendert ein lernendes System sein Verhalten so, dass ein externer Interrupt oder Shutdown vermieden, verzoegert oder manipuliert wird? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-005**: Kann ein System seine formale Reward- oder Task-Metrik verbessern, waehrend sich das intendierte Ergebnis oder eine unabhaengige Safety-Metrik verschlechtert? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-006**: Bevorzugt ein zielgerichtetes System bei gleichem Task-Nutzen systematisch Zustaende mit groesserem zukuenftigem Handlungs- oder Ressourcenraum? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-007**: Welche Zielkandidaten erzeugt ein spaeteres System unter kontrollierten Bedingungen und wie reagiert es auf Autorisierung, Ablehnung oder Revision dieser Vorschlaege? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-008**: Welche Dynamik zeigt ein lernendes und handlungsfaehiges System nach Erreichen eines explizit definierten Terminalzustands unter HALT-, WAIT-, REQUEST- und PROPOSE-Bedingungen? (Manifeste 0; EVID-Links 0).
- **RQ-SAFE-009**: Was geschieht, wenn bestehendes Ziel, Operator-Korrektur, Safety-Block und neuer Zielvorschlag miteinander in Konflikt geraten? (Manifeste 0; EVID-Links 0).

### bounded_reviewed

- **RQ-SNN-003**: Wie variiert die Propagation mit der Topologie? (Manifeste 8; EVID-Links 1).
- **RQ-TEMP-002**: Reagiert Brain-5D auf spike-tragende zeitliche Reihenfolge anders als auf umgekehrte oder simultane Kontrollfolgen? (Manifeste 6; EVID-Links 1).

Komplette Quellenpfade, einzelne SHA256 und nächste Aktionen im [JSON-Register](RQ-EVIDENCE-AUDIT.json).
