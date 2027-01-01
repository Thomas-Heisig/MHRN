# Begrenzte Arbeitsantworten – Forschungsfragen
Stand 02.01.2027, 00:47. Keine neue EVID-Promotion. Sind fachliche Entscheidungen vorhanden, wird ausschließlich der alte explizit akzeptierte Umfang wiedergegeben. Sonst vorläufige DATA-Antwort, menschliche Review offen.

## RQ-DET-001

Im geprüften CPU-Scope ja: V83 reproduzierte in 20/20 Seed-Paaren alle Spike- und Endzustandshashes über insgesamt 40.000 native Schritte. V80b stellte 12/12 Restore-Paare exakt wieder her. Technische Reproduzierbarkeit, keine allgemeine Laufzeit- oder CUDA-Garantie.

**Grenze:** Historische EVID-01/03/.../15 stammen aus technischen Tests mit dirty Source ohne dokumentierten Human Review; bestehende Einträge bleiben unverändert. V79/V80/V83 wurden vom Autor eng technisch akzeptiert, keine neue wissenschaftliche EVID.

Quellen: [manifest.json](../../../research/experiments/EXP-DET-0001/manifest.json), [DATA-2026-18.json](../../../research/generated/data/DATA-2026-18.json), [REVIEW-CAND-V79-V80-V83.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V79-V80-V83.json), [REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json), [V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

## RQ-STORAGE-001

Teilweise technisch belegt: Die historischen .b5d-Tests meldeten 15 bestanden und einen übersprungenen 50k-Test; V80b reproduzierte 12/12 Persistenz-/Restore-Paare bis 5.000 Neuronen/20.000 Synapsen exakt, auch mit nichtleeren Queues; fehlende Sidecars wurden abgewiesen.

**Grenze:** Historische .b5d-Quelle war dirty. V80b belegt den getesteten Restore-Vertrag, nicht vollständige Speicherung aller zukünftigen Core-, EXIF-, PAN- oder CUDA-Zustände allein im .b5d-Format. Alte EVID bleiben unverändert; akzeptierte technische Interpretation, keine neue EVID.

Quellen: [manifest.json](../../../research/experiments/EXP-STOR-0001/manifest.json), [DATA-2026-16.json](../../../research/generated/data/DATA-2026-16.json), [REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json), [V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

## RQ-5D-003

Im V77-Aufbau ja, aber nicht als Vorteil: geometrisch erzeugte 5D-Graphen hatten bei 128/512 Neuronen geringere mittlere Strukturmodularität (0,525/0,582) als 2D (0,675/0,729), 3D und 4D, jedoch höhere Modularität als die getesteten Zufalls- und Shuffle-Graphen.

**Grenze:** 192 Arme, gewählte Konstruktion, gematchte Grad-/Gewicht-/Delay-Budgets; kein Beleg funktioneller Überlegenheit oder generelle Widerlegung aller 5D-Geometrien. Autor akzeptierte begrenzte Interpretation, keine neue EVID.

Quellen: [REVIEW-CAND-V77.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json), [REVIEW-CAND-V77.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json.owner-interpretation.json), [V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

## RQ-5D-005

V77 lieferte für 48 Readressierungsvergleiche mit identischer Verdrahtung exakt gleiche Ergebnisse; bei unterschiedlich geometrisch erzeugter Verdrahtung änderte sich Strukturmodularität, aber 5D war 2D/3D/4D nicht überlegen. Bloße Koordinatendimension ist in diesem Aufbau kein nachgewiesener dynamischer Vorteil.

**Grenze:** Nur 128/512 Neuronen und die gewählte Konstruktion; Robustheit und Lernleistung außerhalb dieser Messungen offen, keine neue EVID.

Quellen: [REVIEW-CAND-V77.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json), [REVIEW-CAND-V77.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json.owner-interpretation.json), [V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

## RQ-EVAL-002

Vorläufig positive begrenzte DATA-Antwort: Der isolierte CLI-Rerun vollendete 50/50 Arme auf zehn Seeds; Lernen 314/400 (78,5 %) versus je 200/400 (50 %) ohne Lernen, Sham, Gewichtsreset und Gewichts-Shuffle. Holm-p 0,0078125; alle Seeds verbesserten sich.

**Grenze:** Vorstrukturierte Populationen und bekannte Klassen, keine autonome Logik. Dashboard-Läufe wegen AI-Paketgrenze ungültig und unverändert erhalten. Klar begrenzter CLI-DATA-Befund; tatsächliche menschliche Review und EVID offen.

Quellen: [LOCAL-EVAL002-CLI-20270101-TECHNICAL-REVIEW.md](../../../research/reports/cloud-import-20270101/LOCAL-EVAL002-CLI-20270101-TECHNICAL-REVIEW.md), [LOCAL-EVAL002-CLI-20270101-TECHNICAL-REVIEW.json](../../../research/reports/cloud-import-20270101/LOCAL-EVAL002-CLI-20270101-TECHNICAL-REVIEW.json), [manifest.json](../../../research/experiments/EXP-LOCAL-EVAL002-20270101/manifest.json)

## RQ-EVAL-003

Nein im historischen freien 1000-Tick-V1-Protokoll: alle drei isolierten CLI-Wiederholungen reproduzieren max. v-Abweichung 99,5811 und u-Abweichung 13,9960; je ein zusätzlicher nativer Spike gegenüber Brian2. Die exakten freien Trajektorien sind nicht konform.

**Grenze:** Kein allgemeines Scheitern des lokalen Schrittvertrags. Der neuere V2-Diagnoseversuch RQ-EVAL-007 ist separat und ändert die V1-Negativdaten nicht; Dashboard-Threadfehler bleibt getrennt. Keine neue EVID.

Quellen: [LOCAL-EVAL003-TECHNICAL-REVIEW.md](../../../research/reports/cloud-import-20270101/LOCAL-EVAL003-TECHNICAL-REVIEW.md), [LOCAL-EVAL003-CLI-20270101-TECHNICAL-REVIEW.md](../../../research/reports/cloud-import-20270101/LOCAL-EVAL003-CLI-20270101-TECHNICAL-REVIEW.md), [LOCAL-EVAL003-CLI-20270101-TECHNICAL-REVIEW.json](../../../research/reports/cloud-import-20270101/LOCAL-EVAL003-CLI-20270101-TECHNICAL-REVIEW.json)

## RQ-EVAL-007

V2-Diagnose stützt den begrenzten lokalen Einzelschrittvertrag und die numerische Verstärkungs-/Schwellwertdiagnose (H-EVAL-007-A/B). Der strikte freie Trajektorienvergleich bleibt bei alten gematchten Stimulushüllen 0/12 und bei neuen Hüllen 10/12, also nicht universell exakt.

**Grenze:** Der 1000-Tick-V1-Negativbefund bleibt gültig. Lokaler Befund in festgelegten Modellen, keine biologische oder allgemeine Framework-Gleichwertigkeit, menschliche Review offen.

Quellen: [manifest.json](../../../research/experiments/EXP-LOCAL-EVAL003-V2-20270101/manifest.json), [report.md](../../../research/experiments/EXP-LOCAL-EVAL003-V2-20270101/report.md), [statistics.json](../../../research/experiments/EXP-LOCAL-EVAL003-V2-20270101/analysis/statistics.json)

## RQ-SNN-006

Ja im registrierten Drei-Neuronen-Modell: unter konstantem Reiz erfüllten alle zehn Parameterrealisierungen die vorab definierten Stabilitätsgrenzen, ohne Reiz waren sie nach Einlauf inaktiv. 20 Läufe à 100.000 Ticks; alte und neue Stabilitätsentscheidungen 20/20 identisch, 19/20 numerisch.

**Grenze:** Autor hat exakt diese begrenzte Interpretation akzeptiert. Keine Aussage zu selbstständiger Aktivität, autonomem Lernen, Biologie, externer Replikation oder neuer EVID.

Quellen: [report.md](../../../research/experiments/EXP-LOCAL-SNN006-V2-20270101/report.md), [statistics.json](../../../research/experiments/EXP-LOCAL-SNN006-V2-20270101/analysis/statistics.json), [owner-interpretation-local.json](../../../research/experiments/EXP-LOCAL-SNN006-V2-20270101/owner-interpretation-local.json)

## RQ-EVAL-006

Der historische EVID-2026-18-Review stützt den eng begrenzten V2-Einzelschritt-/Refractory-Vertrag für Izhikevich-2003, lif-current-v1 und das gemappte Refractory-Modell; alle H-EVAL-006 A/B/C Endpunkte auf den drei Seeds 22001–22003 bestanden.

**Grenze:** Originaldaten-Hash wiederhergestellt und Autorentscheidung zur Provenienz dokumentiert, aber keine neue wissenschaftliche Entscheidung. Historische EVID-18-Scope bleibt, derzeitiger Claim-Gesamtstatus inconclusive unverändert: keine universelle Langzeitidentität oder unabhängige Replikation.

Quellen: [EVID-2026-18.json](../../../research/registry/evidence/EVID-2026-18.json), [manifest.json](../../../research/experiments/EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1/manifest.json), [confirmatory_result.json](../../../research/experiments/EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1/DATA/confirmatory_result.json), [human_review.json](../../../research/experiments/EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1/human_review.json), [EVIDENCE_PROMOTION_STATUS.json](../../../research/experiments/EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1/EVIDENCE_PROMOTION_STATUS.json), [EVID18-RECOVERY-SOURCE-BRIDGE-20270101.json](../../../research/reports/human-review-20270101/EVID18-RECOVERY-SOURCE-BRIDGE-20270101.json)

