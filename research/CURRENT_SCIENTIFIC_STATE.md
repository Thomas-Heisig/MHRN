# Current Scientific State

**Redaktioneller Stand:** 24. Oktober 2026; letzte hier integrierte kanonische EVID-Promotionen: 27. September 2026

Dieses Dokument ist der kurze Einstieg in den aktuellen wissenschaftlichen Zustand. Historische DATA, EVID-Entscheidungen und eingefrorene Publikationen bleiben unverändert in ihren datierten Verzeichnissen.

**Spätere getrennte Arbeitsbilanz (01.01.2027):** [Forschungssynthese und menschliche Entscheidungen zu acht Prüfpaketen](publications/2026-12-30_mhrn-reader-revision/REVIEW_UND_FORSCHUNGSSYNTHESE_2027-01-01.md). Sie ergänzt diesen historischen Stand, ohne EVID-Register, frühere Befunde oder Publikationszeiger zu überschreiben.

## Methodischer Status der KI-Nutzung

MHRN wird als **assistierte Einzelautorschaft mit verteilter KI-Unterstützung** entwickelt. KI-Systeme werden für Recherchehinweise, Gegenargumente, Strukturierung, Codeentwürfe, Tests, Fehlersuche und Review-Vorschläge eingesetzt. Diese Nutzung wird nicht nur offengelegt, sondern ist selbst Teil des methodischen Forschungsprogramms: Die Trennung von Vorschlag, Prüfung, Freigabe, Ausführung, Human Review, EVID und Veröffentlichung wird als prüfbarer Prozess behandelt.

Die KI ist dabei weder wissenschaftlicher Autor noch Quellen- oder Evidenzautorität. Thomas Heisig trägt die menschliche Verantwortung für Auswahl, Freigabe, Behauptungen und Veröffentlichung.

Die externe Geltung bleibt offen: interne Tests, Human Reviews, EVID-Registrierungen, GitHub-Releases und DOI-Zuweisungen ersetzen keine unabhängige Replikation oder externe fachliche Kritik. Der öffentliche Replikationsaufruf unter `INDEPENDENT_REPLICATION.md` ist daher ein zentraler nächster Schritt. Auch negative oder Null-Replikationen werden als wissenschaftlich relevante Ergebnisse akzeptiert.


Die Dashboard-Archivierung ist metadata-only: Einzelne Experimente und
Experimentreihen können aus der Arbeitsansicht ausgeblendet und wiederhergestellt
werden, ohne kanonische DATA-, Manifest- oder Workflow-Artefakte zu verschieben
oder wissenschaftlich umzuschreiben.
Teilweise archivierte Reihen werden im Dashboard als `partial` mit archivierten
und gesamten Kinderexperimenten ausgewiesen und aus der aktiven Reihenliste
entfernt.
Das Archiv ist im Frontend standardmäßig geschlossen und bietet eine gemeinsame
Suche für archivierte Reihen und Einzelexperimente.

Die öffentliche Projektattribution ist mit ORCID `0009-0002-9589-1872` für
Thomas Heisig verknüpft. Diese Autorenidentität ist von technischen Runtime-
Profilen getrennt; private Kontaktdaten aus dem ORCID-Datensatz werden nicht
gespeichert.
Für GitHub-Release-Archive ist `.zenodo.json` mit derselben öffentlichen
ORCID-Creator-Verknüpfung hinterlegt. Der Alpha.6-Software-Record ist unter `https://zenodo.org/records/22860683`
mit Versions-DOI `10.5281/zenodo.22860683` verifiziert. Alpha.7 und Alpha.8
sind ebenfalls veröffentlicht; zuletzt verifizierter Software-DOI:
`10.5281/zenodo.23437187`. Der separate Publikations-DOI von Edition 1.8
bleibt ausstehend; ein Software-DOI
ist weder Publikations-Peer-Review noch EVID.
Das öffentliche OSF-Autorenprofil ist unter
`https://osf.io/user/p34uq` verknüpft; ein öffentliches OSF-Projekt oder eine
OSF-Registrierung für MHRN ist nicht verifiziert.

Der aktuelle Hugging-Face-Publikationsnamespace ist `ThomasHeisig`; die
historischen `superdigger`-Pfade bleiben als Legacy-Provenienz erhalten.

## Aktuelle Publikation

- **Recursive Epistemics / Rekursive Epistemik, Edition 1.8 — current WIP**
- Einstieg: `research/publications/2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md`
- unmittelbarer Vorgänger: Edition 1.7
- frozen empirical baseline: Edition 1.5 / `EXP-EMP-20260913-A3`
- 1.8 nutzt die für 2.0 geplante elfteilige Struktur, ohne Softwareversion oder Evidenzstatus hochzustufen
- offene menschliche wissenschaftliche Reviews: keine offenen Einträge fuer `EXP-GEN-0041` und `EXP-S6-SEM-CL-003`; beide Entscheidungen sind als `accepted_as_interpretation` archiviert
- CL-003 bleibt DATA-only; die Human-Review-Entscheidung fuehrt keine automatische EVID-Promotion aus
- unabhängige Replikation: unvollständig
- automatische EVID-Promotion: deaktiviert

## Forschungs- und Dokumentgovernance

Der normative Vertrag fuer Aufbau, Nutzung und Interpretation seed-gebundener
DATA steht unter
[`research/specifications/SEED_DATA_CONTRACT.md`](specifications/SEED_DATA_CONTRACT.md).
Er ist gemeinsam mit der jeweiligen Preregistration, Experiment-ID,
Bedingung und den DATA-/Digest-Artefakten zu zitieren.

`docs/` und `research/` werden durch `scripts/audit_document_governance.py` nach Typ, Status, Autorität, Mutabilität, Zitierregel und Evidenzrolle geprüft. Edition 1.8 ergänzt einen deterministischen Publikationsbuilder, vollständiges gepinntes Datei-/Abschnittsinventar, Research-Object-Projektionen, Creation-/Edition-/Experimentgenealogien, Vorgängerforschungs-Mapping und Quellenmetadaten. Diese Projektionen ersetzen keine Primärartefakte und zertifizieren keine semantische Vollständigkeit.

## Stage 0 — korrigierter wissenschaftlicher Reifestand

Die bisherige Scientific-Timeline-Projektion von 50 % war gegenüber dem aktuellen Repository veraltet. Für die Einzelzell-Konformität existieren inzwischen `RQ-EVAL-006` sowie die drei expliziten Hypothesen `H-EVAL-006-A/B/C`, ein vor der Ausführung eingefrorenes konfirmatorisches Protokoll (`PREREG-EVAL-006-V2`) und quellengebundene Confirmatory-DATA aus `EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2`.

Der eng definierte `single_neuron_scientific_readiness`-Vertrag steht weiterhin auf **100 %**. Dieser Wert beschreibt nur die Erfüllung seines scoped Readiness-Vertrags. Für die breitere Scientific-Maturity-Timeline gelten zusätzlich Human-EVID und unabhängige Replikation. Nach dem kanonischen Gewichtungsmodell ergibt sich aktuell:

- RQ/H: **met** = 15 %;
- eingefrorenes Protokoll: **met** = 20 %;
- source-bound DATA: **met** = 20 %;
- Human-reviewed EVID: **met** = 20 % von 20 % (Human Review und kanonische EvidenceEngine-Promotion über `EVID-2026-18` abgeschlossen);
- externer Referenzvergleich / unabhängige Replikation: **partial** = 7,5 % von 15 %;
- Attribution: **met** = 10 %.

Die Human Review des scoped Claims ist inzwischen abgeschlossen und unterstützt die enge Konformitätsaussage. Eine EVID-Promotion wurde trotzdem **nicht** erzwungen: Der historische Stage-0-Lauf besitzt kein EvidenceEngine-kompatibles `manifest.json` mit aufgezeichneter Validity, Clean-Tree-Status, `provenance_digests` und `source_freeze_sha`. Diese fehlenden historischen Provenienzfelder werden nicht rückwirkend erfunden.

Damit beträgt die aktuelle **Gesamt-Scientific-Maturity von Stage 0 = 92,5 %**. Der historische V2-Lauf bleibt wegen seines alten Provenienzvertrags selbst nicht promotion-eligible; diese Lücke wurde jedoch prospektiv durch `EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1` geschlossen. Nach dokumentiertem Human Review wurde der scoped Claim über den aktuellen EvidenceEngine-Pfad als `EVID-2026-18` registriert. Das 20-%-Kriterium `reviewed_evidence` steht damit auf `met`. Das unabhängige Replikationskriterium bleibt separat `partial` und trägt weiterhin nur 7,5 von 15 Prozentpunkten.

Die Human Review ist unter `research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/human_scientific_review.json` dokumentiert. Der separate Status `EVIDENCE_PROMOTION_STATUS.json` hält fest, dass der Review den scoped Claim unterstützt, die EVID-Promotion wegen der fehlenden historischen EvidenceEngine-Provenienz aber blockiert bleibt. Weder Review noch spätere Promotion dürfen biologische Gleichwertigkeit oder unabhängige Replikation erzeugen.

Diese formale Provenienzlücke wurde inzwischen **prospektiv** adressiert, nicht rückwirkend repariert: `EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1` wurde unter `PREREG-EVAL-006-V2-PROMO-R1` mit den vorab deklarierten neuen Seeds `22001–22003` ausgeführt. Der wissenschaftliche Lauf am Freeze-Commit `0376142b16a092c674653ee61c10d8137671eacf` war clean-tree, `validity.valid=true`, ohne Runtime-/Fatal-Fehler und mit vollständigen `provenance_digests` sowie `source_freeze_sha=36764dde292a3934523b21c5d9559319a0d8c9a8763c9ab3dc1c5cbbc246e850`. Alle drei eingefrorenen Hypothesenbedingungen bestanden; der maximale Izhikevich-Lokalfehler betrug `4.5474735088646412e-13`, der maximale LIF-Fehler `7.1054273576010019e-15`.

Der Promotion-Lauf selbst bleibt als ausgeführte DATA unverändert; seine automatische Promotion ist weiterhin deaktiviert. Der Human Review durch Thomas Heisig vom 18.09.2026 wurde zusätzlich in das vom EvidenceEngine verlangte kanonische `human_review.json` abgebildet. Die anschließende getrennte Promotion erzeugte `EVID-2026-18` für `CLAIM-EVAL-006`. Diese Registrierung ändert weder die historische V1-Negativspur noch die Unabhängigkeitsgrenze: `independent_authorship_replication=false` bleibt bestehen.

## Stage 1 — konsolidierter wissenschaftlicher Reifestand

Die frühere 30-%-Projektion und der zwischenzeitliche 75-%-Stand sind durch den prospektiven Promotion-Lauf überholt. Die kanonische Stage-1-Baseline bleibt `RQ-SNN-003 / H-SNN-003-B` mit der verknüpften Topologie-DATA-Linie `STAGE1-TOPOLOGY-LINE-001`: `EXP-S1-TOPO-V2-20260918` als primärer präregistrierter Lauf und `EXP-S1-TOPO-V3-R1-20260918` als korrigierte interne Replikation mit neuen Seeds. Der fehlerhaft analysierte erste V3-Lauf bleibt unverändert als Auditspur.

Zur Schließung des heutigen EvidenceEngine-Provenienzvertrags wurde `EXP-S1-TOPO-PROMO-R1-20260927` prospektiv präregistriert, eingefroren und mit den frischen Seeds 6301–6320 ausgeführt. Der Lauf verwendete weiterhin 64 Neuronen, 246 Kanten, Synapsengewicht 55 und 128 Ticks. Er war clean-tree, `validity.valid=true`, hatte null Runtime-/Fatal-Fehler und vollständige `provenance_digests` mit gültigem `source_freeze_sha`. Designintegrität, Ceiling-Resolution-Kriterium und alle fünf registrierten First-Output-Latency-Replikationskontraste bestanden.

Der kanonische Human Review durch Thomas Heisig trägt die Entscheidung `supports` ausschließlich für `CLAIM-S1-TOPO-001`. Er bewahrt ausdrücklich die nicht signifikanten `half_activation_latency_censored`-Kontraste und hält fest, dass die Daten **keine 5D-Überlegenheit** zeigen. Die anschließende separate EvidenceEngine-Promotion erzeugte `EVID-2026-19`.

Nach dem unveränderten Gewichtungsvertrag beträgt die Stage-1-Scientific-Maturity deshalb jetzt **85 %**:
- RQ/H: **met** = 15 %;
- eingefrorenes Protokoll: **met** = 20 %;
- source-bound DATA: **met** = 20 %;
- Human-reviewed EVID: **met** = 20 % von 20 %;
- unabhängige Replikation: **open** = 0 % von 15 %;
- Attribution: **met** = 10 %.

Die EvidenceEngine setzt `CLAIM-S1-TOPO-001` und `H-SNN-003-B` nach ihrem generischen Mehr-EVID-Vertrag weiterhin auf `inconclusive`, weil eine einzelne EVID-Registrierung nicht automatisch einen globalen Claim-Status `supported` erzeugt. Das widerspricht nicht dem Human Review `supports`; die Stage-Maturity zählt hier die abgeschlossene kanonische Review-/EVID-Pipeline, nicht eine künstliche Hochstufung des globalen Claim-Status.

Als zweite getrennte Funktionslinie wird `STAGE1-TEMPORAL-ORDER-LINE-002` mit `RQ-TEMP-002 / H-TEMP-002-A` geführt. Der historische Lauf `EXP-S1-TEMP-ORDER-V2-20260919` bleibt reviewed DATA. Die prospektive Promotion-Replikation `EXP-S1-TEMP-PROMO-R1-20260927` wiederholte den Sechs-Neuronen-/Zweikanal-Task auf 20 frischen Seeds und 120 Läufen mit identity-destroyed Kontrolle unter dem aktuellen Provenienzvertrag. Intact forward/reverse accuracy lag bei Median 1,0, identity-destroyed bei 0,0, der gepaarte Median-Delta bei 1,0 mit CI [1,0;1,0] und p=1,907×10^-6. Der kanonische Human Review durch Thomas Heisig lautet `supports` mit ausdrücklicher Perfect-Score-/Ceiling-Floor-Einschränkung. Die simultane Bedingung ist gemäß Preregistration ein nicht-inferentieller Task-Adequacy-Control: Erfolg bedeutet gleiche erste Output-Ticks und Decoderlabel `simultaneous`, nicht 100-%-Order-Accuracy. Die getrennte EvidenceEngine-Promotion erzeugte `EVID-2026-20`.

Stage 1 bleibt trotz der zweiten EVID-Linie bei **85 %**. Das Reviewed-Evidence-Kriterium war durch `EVID-2026-19` bereits vollständig erfüllt; `EVID-2026-20` erweitert die Evidenzbreite, erfüllt aber nicht die unabhängige Replikationskomponente. Die Temporal-Linie bleibt funktional eigenständig und ist keine unabhängige Replikation der Topologielinie.

Die nächste 7,5-%-Stufe bis 92,5 % erfordert eine unabhängig implementierte Referenz-/Cross-Implementation-Replikation des zentralen Topologie-Claims. Eine echte externe, unabhängig autorisierte Replikation bleibt darüber hinaus die Voraussetzung für die vollständige Replikationskomponente. `RQ-5D-005 / H-5D-005-A` bleibt separat offen; aus `EVID-2026-19` darf kein 5D-Überlegenheitsclaim abgeleitet werden.

Kanonische Maschinenbaseline: `research/registry/stage1_baseline.json` (`STAGE1-SCIENTIFIC-BASELINE-20260925`).  
Kanonische Topologie-EVID: `research/registry/evidence/EVID-2026-19.json`.  
Kanonische Temporal-Order-EVID: `research/registry/evidence/EVID-2026-20.json`.  
Topologie-Promotionsstatus: `research/experiments/EXP-S1-TOPO-PROMO-R1-20260927/EVIDENCE_PROMOTION_STATUS.json`.  
Temporal-Promotionsstatus: `research/experiments/EXP-S1-TEMP-PROMO-R1-20260927/EVIDENCE_PROMOTION_STATUS.json`.

### Efficiency-Quarantäne und Reference-Replikationspfad

Die nach `EVID-2026-19` explorativ berechneten Effizienzverhältnisse wurden nicht rückwirkend in den Topologie-Claim aufgenommen. `H-SNN-003-C / CLAIM-S1-EFFICIENCY-001` bleiben `untested` mit leerer Evidence-Liste. Die dafür angelegte `PREREG-S1-TOPO-EFFICIENCY-R1` ist nach der gültigen Pre-Freeze-Kalibration `CAL-S1-TOPO-EFFICIENCY-R1-20260927` blockiert: Im registrierten Current-Bereich 70–140 blieb die mediane `final_active_fraction` für 3D bei 1,0 und für 5D bei 0,828125; die vorab definierten Recruitment-Matching-Gates wurden nicht erreicht. Der Status ist `DRAFT_CALIBRATION_GATE_FAILED_FREEZE_BLOCKED`; eine Evaluation wurde nicht ausgeführt. Das ist ein gültiger negativer Kalibrationsbefund, keine EVID.

Diese Efficiency-Linie kann den Stage-1-Maturity-Score auch bei einem späteren positiven, getrennten EVID-Pfad nicht über 85 % anheben, solange die Replikationskomponente offen ist: `reviewed_evidence` ist bereits mit 20/20 erfüllt.

Für den nächsten 7,5-%-Schritt ist `PREREG-S1-TOPO-REFERENCE-R2` der aktive projektseitige Cross-Implementation-Pfad mit Brian2 2.10.1. R1 wurde nach Freeze, aber vor jeder Reference-DATA, wegen der dokumentierten Topologie-Mapping-Ambiguität abgebrochen und bleibt historische Provenienz mit 0 Replikationspunkten. Brian2 wird als externe Referenzsoftware verwendet und gemäß Stimberg, Brette & Goodman (2019), *eLife* 8:e47314, DOI 10.7554/eLife.47314 attribuiert; die Software bleibt unter CeCILL 2.1 und wird nicht durch die MHRN-MIT-Lizenz relicensed. Lizenz- und Attributionsprovenienz stehen zusätzlich in `THIRD_PARTY_NOTICES.md`.

Der Reference-Pfad ist vor Reference-DATA fail-closed. Der Mechanismen-Audit identifiziert Threshold-Adaptation und Homeostasis als aktiv und timing-relevant; Energy und Traces werden zwar fortgeschrieben, sind für die registrierten Spike-Endpunkte aber nicht rückgekoppelt. Vor Freeze müssen Ein-/Mehrtick-Integratorparität, expliziter Reset, Zwei-Neuronen-Synapsen-/Delay-Parität, Mechanismen-Audit, Runner-Blinding/Unabhängigkeit und Seed-Freshness bestanden sein. Die MHRN→Brian2-Übersetzung ist in `reference/stage1_topology_brian2/TRANSLATION.md` separat dokumentiert. Der vollständige Brian2-Runner und der getrennte Verifier sind implementiert, aber eine Reference-Evaluation bleibt ohne spätere explizite Autorisierung gesperrt.

Die projektseitige Cross-Implementation kann bei erfolgreichem Human Review höchstens **partial replication = 7,5/15** zum Replikationsblock beitragen und Stage 1 damit auf 92,5 % anheben. Volle 15/15 bleiben einer tatsächlich externen, unabhängig kontrollierten und autorisierten Replikation vorbehalten. Failed oder Inconclusive Reference Replication erhöhen den Score nicht und müssen ebenso sichtbar bleiben.

## Aktueller Schwerpunkt: Stage 6

### Semantization / Continual Learning

- `EXP-S6-SEM-CL-001`: positiver Mechanismusbefund gegenüber No-Replay unter seinem eingefrorenen Protokoll.
- `EXP-S6-SEM-CL-002`: kein bestätigter Vorteil semantischer Prototypen gegenüber gematchtem Raw-Replay; H1 wurde unter diesem Protokoll in der menschlichen Projekt-EVID als falsifiziert klassifiziert.
- `EXP-S6-SEM-CL-003`: genau einmal autorisierte, freeze- und hash-gebundene Kampagne mit 84 Runs = 12 Seeds × 7 Bedingungen; Runner-Klassifikation `H1_negative_H2_negative`.
- C1, C2 und C4 erfüllen die präregistrierten Erfolgsregeln nicht. C3 (`S20 − X20`) ist positiv und zeigt relevante nicht-zufällige Struktur, aber keinen bestätigten Vorteil gegenüber Raw-Replay.

Die aktuelle DATA-only-Zwischenbilanz lautet:

> Unter den bisher untersuchten Bedingungen liegt der nachweisbare Beitrag primär im Replay. Die semantische Verdichtung erhält relevante Struktur, zeigt aber bislang keinen präregistriert bestätigten Zusatznutzen gegenüber gematchtem Raw-Replay.

CL-003 bleibt **DATA, nicht EVID**, bis die Human Review abgeschlossen ist. Die historische Detailbilanz bleibt unter `research/publications/2026-09-15_recursive-epistemics_v1.7/STAGE6_CL001_CL003_BALANCE.md` erreichbar und wird von 1.8 nicht umgeschrieben.

### Entscheidungsgate für SemanticMemory

Aus CL-003 folgt kein automatisches CL-004. Nach Human Review gilt weiterhin:

- **A:** spezialisierte Nebenrolle; Raw-Replay bleibt Referenz; keine weitere Semantikprüfung.
- **B:** genau eine theoretisch begründete alternative Rolle in genau einem neuen präregistrierten konfirmatorischen Experiment; bei negativem Ergebnis folgt A.
- **C:** Rollenfrage parken, bis Prediction Error oder World Model eine konkrete funktionale Notwendigkeit erzeugen.

Eine serielle Rettung durch immer neue Rollenannahmen ist nicht zulässig.

## Aktuelle Review- und Replikationslage

### Determinismus / `RQ-DET-001`

Der historische Lauf `EXP-BATCH-20260914074039-03` ist nach dem aktuellen semantischen Vertrag ein direkter Test von `RQ-DET-001 / H-SNN-003-A`. Für drei Seeds stimmen die A/B-Replikapaare innerhalb von `recurrence_off` und `recurrence_on` in den registrierten Antwortgrößen überein. Der Befund ist damit ein positiver Same-Seed-Determinismusbefund **innerhalb dieses kleinen Protokolls**.

Er bleibt dennoch **nicht EVID**, weil der historische Lauf mit `git dirty: true` erzeugt wurde. Die semantische Korrektur heilt keine Provenienzlücke. Der nächste wissenschaftlich saubere Schritt ist deshalb ein clean-tree, hash-gebundener Replikationslauf mit denselben vorab fixierten Bedingungen und anschließender Human-EVID-Entscheidung.

Zusätzlich gilt die AIRR-Regel: Bei semantischem `MISMATCH` wird öffentliches/report-level `ai_confidence` deterministisch auf `0.0` gesetzt; der ursprüngliche Modellwert bleibt nur im append-only Auditpfad erhalten. AIRR bleibt Interpretation, nicht Evidenzinstanz.

### Topologie / `H-SNN-003-B`

`EXP-GEN-0047` bleibt als methodisch wichtiger Vorgänger erhalten: technisch reproduzierbar und semantisch `DIRECT_MATCH`, aber wegen drei Neuronen, zwei Feed-forward-Synapsen und fehlender kausaler Geometrie-zu-Graph-Kopplung `INADEQUATE_TO_TEST_HYPOTHESIS`. Die damaligen identischen Resultate über 1D/2D/3D/5D sind deshalb weder Topologie-Nullbefund noch Widerlegung eines 5D-Effekts.

Der nachfolgende, vor Ausführung präregistrierte Lauf `EXP-S1-TOPO-V2-20260918` / `topology_propagation_v2` adressiert **`RQ-SNN-003 / H-SNN-003-B` als Stage-1-Topologiefrage**, nicht die stärkere dimensionsspezifische 5D-Hypothese. Das Design verwendet 64 Neuronen und 246 Kanten je Evaluationsbedingung, identische Gewichte/Delays/Stimulation, sechs vorab definierte Topologien, getrennte Kalibrier- und Evaluations-Seeds sowie ein Activity-Adequacy-Gate. Das Gate bestand bereits bei Synapsengewicht 55.0; anschließend wurden 120 Evaluationsläufe über 20 gepaarte Seeds ausgeführt. Designintegrität und deterministische lokale Neuberechnung bestanden.

Unter diesem eingefrorenen Regime wurden präregistrierte Unterschiede in `active_fraction` und/oder `first_output_latency_censored` zwischen mehreren Topologiepaaren beobachtet; die Holm-korrigierten exakten gepaarten Sign-Tests tragen die primäre Inferenz. Die deterministischen Bootstrap-95%-Intervalle beschreiben die gepaarten Medianunterschiede zusätzlich, sind bei vollständig identischen gepaarten Differenzen aber erwartungsgemäß degeneriert und daher kein eigenständiger zusätzlicher Evidenzbeitrag.

Für `active_fraction` liegt eine klare **Messbereichsgrenze im getesteten Regime** vor: 1d, 2d und 3d erreichen in der Evaluation jeweils eine Median-Aktivierungsfraktion von 1,0; die Kontraste 1d→2d und 2d→3d besitzen deshalb Median-Differenz 0, Bootstrap-CI [0,0] und Sign-Test p=1. Das ist kein belastbarer Nachweis der Gleichheit dieser Topologien, sondern zeigt, dass dieser Endpunkt bei den drei Bedingungen im gewählten Stimulus-/Gewichtsregime sättigt. Die diskriminierende Information von `active_fraction` beginnt erst bei den Kontrasten zu 5d beziehungsweise innerhalb der 5d-/Kontrollfamilie.

Der Name `first_output_latency_censored` darf nicht als tatsächliche Zensierung der beobachteten 1d-Latenzen missverstanden werden. Das Präregistrat setzt ein Evaluationsfenster von 128 Ticks; nur ein vollständig ausbleibender Output wird mit dem Sentinel `129 = ticks + 1` kodiert. Die gespeicherten Evaluationsdaten enthalten keine solche Sentinel-Kodierung. Der 1d-Median von 19 Ticks ist daher ein beobachteter, nicht zensierter Wert. Die Latenzkontraste tragen in diesem Datensatz den breiteren und über alle fünf Primärkontraste konsistenten Unterschied.

Alle sechs Bedingungen besitzen dasselbe globale Kantenbudget von 246. Unterschiede zwischen 1d/2d/3d/5d/`5d_shuffled`/`random_graph` sind deshalb **keine simple Dichte- oder Sparsity-Differenz**, sondern entstehen aus der unterschiedlichen Anordnung der gematchten Kanten unter den jeweiligen Konstruktionsregeln. Der zulässige Befund bleibt eng: **Die konkrete Netzwerktopologie beeinflusst in diesem kontrollierten 64-Neuronen-Regime die Propagationsdynamik.** Der Laufstatus lautet `SUPPORTED_WITHIN_PREREGISTERED_PROTOCOL`; die begrenzte Interpretation ist human-reviewed akzeptiert, bleibt aber DATA und erzeugt keine automatische EVID-Promotion.

Die anschließende interne Replikationslinie wurde bewusst als neue DATA erzeugt. `EXP-S1-TOPO-V3-20260918` führte zwar erfolgreich 120 Läufe aus und zeigte bereits dieselbe Richtung, musste aber für die konfirmatorische Interpretation verworfen werden, weil der Runner die Holm-Korrektur fälschlich in zwei Familien zu je fünf Tests statt in der präregistrierten einen Familie von zehn zeitaufgelösten Primärtests anwendete. Die Rohdaten und Originalstatistik bleiben unverändert als Auditspur erhalten.

Die korrigierte Neuausführung `EXP-S1-TOPO-V3-R1-20260918` verwendet neue Seeds 6201–6220 und hält 64 Neuronen, 246 Kanten, Synapsengewicht 55.0, Stimulus und 128-Tick-Fenster konstant. Die eine Holm-Familie über alle zehn Primärtests ist nun korrekt implementiert und deterministisch verifiziert. Beide vorab definierten Ceiling-Resolution-Kriterien bestehen: `activation_auc_0_32` trennt 1d→2d mit Median-Δ +4,4140625 (CI95 [4,3671875; 4,4296875], Holm-p ≈ 1,91×10^-5) und 2d→3d mit +1,4609375 (CI95 [1,3671875; 1,4921875], Holm-p ≈ 1,91×10^-5). Die Halbaktivierungslatenz fällt entsprechend von Median 10 auf 6 auf 4 Ticks; die beiden low-dimensionalen Kontraste sind signifikant. Damit ist gezeigt, dass die terminale `active_fraction=1.0`-Sättigung von V2 die zeitliche Propagationsdynamik zwischen 1d/2d/3d verdeckte, nicht dass diese Topologien dynamisch gleich waren.

Zusätzlich repliziert R1 alle fünf V2-Kontraste der `first_output_latency_censored` auf neuen Seeds mit derselben negativen right-minus-left-Richtung und Holm-korrigierter Signifikanz. Die Median-Latenzen bleiben 19, 9, 6, 5, 2 und 2 Ticks für 1d, 2d, 3d, 5d, `5d_shuffled` und `random_graph`. Der zulässige Status lautet deshalb `SUPPORTED_WITHIN_PREREGISTERED_PROTOCOL` auf DATA-Ebene. Dies ist eine **interne Replikation innerhalb derselben Code-/Modellfamilie**, keine unabhängige externe Replikation und keine EVID-Promotion.

Davon getrennt bleibt `RQ-5D-005 / H-5D-005-A` offen/untested. Für einen dimensionsspezifischen 5D-Claim gelten weiterhin die stärkeren Mindestanforderungen von mindestens 1.000 Neuronen pro Bedingung, im Mittel mindestens 10 eingehenden Synapsen, explizit distanzabhängiger Konnektivität, degree-/density-matched Kontrollen, Multi-Neuron-Stimulus, unabhängigen Seeds und sauberer Source-/Graph-Provenienz. Dass `5d_shuffled` und `random_graph` im Stage-1-Lauf teils frühere Output-Latenzen zeigten, unterstreicht gerade, dass aus `H-SNN-003-B` **keine 5D-Überlegenheit** abgeleitet werden darf.

### Stage-6-Kompressionshypothese — nächster vorbereiteter empirischer Schritt

`LP-20260917194217 / OBJ-MEM-COMPRESSION-001` ist human-origin, genehmigt und weiterhin **proposal-only**. Es wurde nicht ausgeführt und besitzt keine Runtime-Autorität. Die neue Frage prüft **Kompression, nicht allgemeine Lernleistung**: `semantic_prototype_replay_10pct_budget` soll bei einem Zehntel des Speicherbudgets mindestens 95 % der Retention von `raw_replay_full_budget` erreichen. Kontrollen sind `no_replay`, `random_prototype_10pct` und `learning_off`.

Die vorab festzulegende Rollenentscheidung lautet: Erfolg stützt eine begrenzte Kompressionsrolle von SemanticMemory unter diesem Protokoll; Misserfolg stützt diese Rolle nicht. Generalisierung, Langzeitgedächtnis und Weltmodell-Brücke bleiben davon getrennte spätere Hypothesen und dürfen den Kompressionstest nicht post hoc retten.

Das historisch genehmigte `LP-20260917194217` bleibt unverändert: seine ursprüngliche Genehmigung enthält noch den damaligen Source-Platzhalter und darf nicht nachträglich umgeschrieben werden. Die Quellprovenienz ist stattdessen in der neuen Proposal-Revision `LP-20260917194217-R1` konkret gebunden: `CL-002-EVID` verweist auf das human-reviewte `EVID.json` mit SHA-256 `c7b1124256fd8018839a8c5c29b30493b68d16bc223d0a3258bcbaca55b1752e`; `CL-003-DATA` verweist auf `results.json` mit SHA-256 `4e74021c0ef838371a3a01061ae1c2dcebb2031b54c15c6169e38c1972d06290`. Beide Sources stehen dort auf `VERIFIED`. Weil sich der Proposal-Inhalt geändert hat, ist R1 **nicht durch die historische Approval gedeckt und benötigt eine neue explizite menschliche Genehmigung**. Vor einer Ausführung bleiben zusätzlich Seed-/Taskplan, Analysevertrag, Ausführungsautorisation und Freeze vollständig zu binden. Approval ist keine Ausführung, DATA oder EVID.

Der nächste methodische Schritt ist die Präregistrierungsvorbereitung von R1. Vor einem `FROZEN`-Status sind kanonische RQ/H-Zuordnung, Speicherbudget-Definition, Seed-/Taskplan, Retentionsaggregation, Äquivalenz-/Inferenzregel, Ausschluss-/Failure-Regeln, Analysevertrag und Source-/Config-Hashes zu binden; R1-Human-Approval und Ausführungsautorisation bleiben separate Gates.

### Methodische Gesamtfolge

Die jüngsten Reviews machen eine für MHRN zentrale Trennung verbindlich:

`semantischer Match ≠ technische Reproduzierbarkeit ≠ Testadäquanz ≠ Provenienz ≠ EVID`.

Ein Experiment kann korrekt registriert und technisch reproduzierbar sein und dennoch die Zielhypothese nicht beantworten. Umgekehrt kann ein positiver technischer Befund wegen mangelhafter Provenienz von einer Evidenzpromotion ausgeschlossen bleiben. Diese Trennung ist inzwischen Teil des kanonischen Forschungsprozesses.

## Weitere priorisierte Forschung

- Stage 0: Modell-/Integrator-/Parameterkonformität und externe Referenzreplikation.
- Stages 2/3: Rekurrenz, Störungsrobustheit, held-out Plastizität, Langzeit-/Ressourcenstabilität.
- Stage 4: modality-specific vs. general controls, Cross-Modal-Transfer, Läsion/Shuffle/Frozen.
- Stage 5: Closed Loop, Real Device, Sensor Loss und Actuator No Effect unter Safety-Gates.
- Stage 6: neuronaler Prediction Error, Mehrschritt-/action-conditioned World Model, decision benefit.
- Spiegel-/Handlungsprädiktion: Stage-4/5/6-Querschnitt; Stage 7 erst bei kausaler Self/Other-Differenzierung.
- 5D: gematchte Dimensions-/Geometrieablation; keine etablierte Überlegenheit.
- biophysikalische Detailmodelle: nur als fragegetriebene Varianten/Ablationen.
- Safety: Zielprovenienz, Misgeneralization, Corrigibility, Interruptibility, Specification Gaming und Post-Objective Transition.
- Prior Art, unabhängige Replikation und externer Quellen-/Similarity-Audit.

## Potenzielle Beiträge / Neuheitsstatus

Edition 1.8 behandelt unter anderem folgende Punkte als **Kandidaten**, nicht als bewiesene Neuheit:

1. Logical Identity / Physical Slot / Synaptic Reduction / Execution Scheduling;
2. Proposal → Approval → Mutation → Journal → Undo;
3. Content Gateway / Compute Backend;
4. source-bound DATA/EVID-Grenzen;
5. rekursive Epistemik als explizit provenance- und gatewayorientierte Verbindung von Forschungsobjekt und Forschungsprozess.

Die externe wissenschaftliche Neuheit bleibt `requires_prior_art_review`.

## Integrität

- `research/publications/2026-09-17_recursive-epistemics_v1.8/REFERENCES.md`
- `research/publications/2026-09-17_recursive-epistemics_v1.8/EXTENDING.md`
- `research/INTEGRITY_AND_ATTRIBUTION.md`
- `research/RELATED_WORK.md`
- `docs/05-quality/RESEARCH_INTEGRITY_GATE.md`
- `docs/00-governance/DOCUMENT_GOVERNANCE.md`

Vor formaler externer Einreichung bleiben menschliche Quellenprüfung, systematische Prior-Art-Prüfung, externe Similarity-Prüfung und fachliche Review erforderlich.


## Digitaler Sinn / Neural Interface — Gesamtarbeitsintegration

Mit der Entscheidung `research/decisions/2026-09-25_digital-sense-neural-interface.md` wird der bestehende Digitalpfad ausdrücklich als zusätzliche sensorische Umweltmodalität behandelt. Das MHRN-Kernmodell bleibt unverändert; neu präzisiert werden die experimentellen Verträge an der Grenze zwischen neuronaler Aktivität und exakten digitalen Prozessen.

Die exakte Payload bleibt außerhalb des SNN. Das Netz verarbeitet eine deklarierte neuronale Repräsentation. Dauerhafte Faktenspeicherung in Synapsen ist **kein Architekturziel** des digitalen Sinnes; internes Working/Episodic Memory, Prediction Error und World Model bleiben dennoch eigenständige Stage-6-Mechanismen.

Ein `100 x 100`-Array ist als experimenteller gemeinsamer PopulationLayout-Kandidat aufgenommen. Es ist weder bewiesene VSA noch bewiesenes Binding. Query und Response dürfen denselben Raum nutzen, benötigen aber Richtung, Phase, correlation_id und Provenienz.

Die vier offenen Prüfachsen sind:
1. Quellentransfer -> `RQ-GW-004`;
2. Query als gelernte Handlung -> `RQ-GW-006`;
3. Modalitätsrouting -> `RQ-GW-002`;
4. Codec/Binding -> `RQ-GW-CODEC-001 / H-GW-CODEC-001-A`, kanonisch registriert als `open` / `untested`.

Keiner dieser Punkte ist durch die Integrationsentscheidung bereits DATA oder EVID.


## Reference R2 supersession (2026-09-27)

R1 was frozen, then **aborted before any reference DATA** after a code-backed audit found that the frozen coordinate-to-label topology wording was not sufficiently unambiguous relative to the canonical `canonical_coords` implementation. R1 contributes **0 replication points** and may never authorize execution.

`PREREG-S1-TOPO-REFERENCE-R2` is the active successor. It preserves the canonical effect targets, strict 50–150% equivalence bounds (including `3d→5d = [-1.5,-0.5]`), endpoints and three-outcome decision rule, while adding executable coordinate ordering and mandatory exact topology/edge mapping parity. R2 execution remains unauthorized until freeze, all gates, hash binding, seed freshness, blinding, and a separate explicit human execution-authorization record are present.

Historical status on 27 September 2026: Stage-1 Scientific Maturity remained **85%**; no Reference DATA, replication classification or replication maturity credit existed then. See the dated execution update below.

## Neuere Ausführungen und methodische Synthese

`EXP-GEN-0048` (29. September) scheiterte mit 99 statt 100 Ticks; sein Manifest erklärt den Lauf für ungültig. Daraus folgt kein negativer Determinismusbefund.

Am 1. Oktober entstanden 23 konzeptuelle Audit-Läufe (PILOT2: 1, REMAINDER: 4, REVIEW: 18) mit insgesamt 276 Datensätzen. Alle Datensätze haben `audit_complete=false`; die Manifeste deklarieren keine direkten Hypothesentests oder wissenschaftliche Evidenz und keinen aufgezeichneten Human Assessment. Die 18 REVIEW-Aufträge stehen auf `PENDING`. Diese Methodenartefakte verändern weder Stage-Scores noch die Liste akzeptierter EVID.

Die quellengebundene Einordnung steht in [Teil IV](publications/2026-09-17_recursive-epistemics_v1.8/parts/04_empirical_programme.md), ihre Erkenntnis- und Entscheidungsfolgen in [Teil X](publications/2026-09-17_recursive-epistemics_v1.8/parts/10_synthesis.md). Nächster Schritt ist die tatsächliche menschliche Bearbeitung der Auditfragen; der Serienname ersetzt sie nicht.

### Stage-3-Größenlauf: technische Verifikation

Der [Benchmark vom 4. Oktober](generated/verification/plastic_network_scale_benchmark_100k_1m.json) erfasst 100.000 Neuronen und 1.000.000 Synapsen über 40 Ticks: rund 153 Sekunden Simulationszeit und 1,03 GB `tracemalloc`-Spitzenwert. Endliche, begrenzte Gewichte sind für diese Last verifiziert. Allgemeine Lernstabilität, andere Topologien und zehn Millionen Synapsen sind damit nicht abgenommen. Die [Synthese](publications/2026-09-17_recursive-epistemics_v1.8/parts/10_synthesis.md) grenzt dies auch gegenüber der Gewichtssättigung im kleineren Lauf ab. Beide Benchmarkartefakte sind ausdrücklich technische Verifikation und keine wissenschaftliche Evidenz; Stage-Scores und EVID-Status ändern sich dadurch nicht.

Die späteren [Schema-v2-Kontrollen](generated/verification/plastic_network_scale_benchmark_v2_asymmetric.json) mit asymmetrischer/symmetrischer STDP und ausgeschaltetem Lernen ergänzen funktionale Aktivitäts- und Diversitätskriterien. Heterogene Lasten behalten aktive Gewichte; der uniforme Kontrolllauf scheitert trotz numerischer Bereichstreue am Aktivitätskriterium. Die detaillierte Einordnung steht in Teil X. Diese Eingrenzung ist technisches Methodenwissen, keine allgemeine Lernstabilitätsaussage und kein neuer wissenschaftlicher Evidenzstatus.


## Reference R2 execution and analysis (2026-10-24)

[EXP-S1-TOPO-REFERENCE-R2-20261024](experiments/EXP-S1-TOPO-REFERENCE-R2-20261024/report.md) completed all 120 runs under the frozen source `e5d2fe71`, following the separately recorded user instruction to begin experiments. The frozen verifier classifies the result as **PARTIAL_REPLICATION** at DATA-analysis level: design integrity passes, all five primary concordance criteria pass, and all five secondary AUC directions match. An internal reconstruction from the raw spike traces confirms the observations and sign/Holm statistics.

This is project-side cross-implementation replication with Brian2, not independent external authorship. Scientific Human Review remains **PENDING**; there is no new EVID or replication-credit/maturity promotion. The execution instruction is not a scientific review decision.

Interpretation must preserve both endpoints: 5D first-output latency is one tick earlier than 3D (paired median), while 5D early-activation AUC is lower by 3.4765625. Shuffled-5D and random-graph controls reach the output three ticks earlier than 5D. These data do not establish a general superiority of five-dimensional geometry. The already frozen matched-5D follow-up retains its AUC primary outcome without result-dependent changes.
