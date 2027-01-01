# Ergänzende begrenzte Forschungsantworten
Keine neue EVID. Teilfragen bleiben im Gesamtumfang offen.

## RQ-SNN-001

Ja im registrierten V1-Aufbau unter konstantem Reiz: zwei saubere, byte-hashgeprüfte Reihen mit je 20 Läufen à 100.000 Ticks. In der Tonic-Drive-Bedingung stabil 300 Spikes pro 1.000-Tick-Fenster nach Einlauf, Variationskoeffizient und relativer Drift 0; alle Stabilitätsflags erfüllt.

**Grenze:** Wiederholung derselben Seeds und Parameter, keine unabhängige Replikation, keine autonome Aktivität. V2/RQ-SNN-006 betrachtet lokale Parameterrobustheit getrennt; fachliche EVID-Freigabe offen.

Quellen: [manifest.json](../../../research/experiments/EXP-GEN-0038/manifest.json), [report.md](../../../research/experiments/EXP-GEN-0038/report.md), [statistics.json](../../../research/experiments/EXP-GEN-0038/analysis/statistics.json), [manifest.json](../../../research/experiments/EXP-GEN-0039/manifest.json), [statistics.json](../../../research/experiments/EXP-GEN-0039/analysis/statistics.json), [AGGREGATE-RECHECK.json](../../../research/reports/rq-aggregate-data-provenance-20270102/AGGREGATE-RECHECK.json)

## RQ-SNN-002

Im getesteten CPU-Scope reproduzierbar: V83 bestätigte 20/20 gepaarte CPU-Trajektorien einschließlich aller Tick-Spikehashes und finaler Zustände exakt. Zwei SNN001-V1-Wiederholungen mit Tonic-Drive 50 lieferten dieselben aggregierten Stabilitätsmetriken bei identischen Seeds.

**Grenze:** Die SNN001-Metrikgleichheit ist nicht automatisch ein Nachweis vollständiger Ereignisfolge; V83 bezieht sich auf seinen eingefrorenen CPU-Vertrag. Keine GPU- oder Universalparität, keine neue EVID.

Quellen: [REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V79-V80-V83.json.owner-interpretation.json), [V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V79-V80B-V83-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json), [statistics.json](../../../research/experiments/EXP-GEN-0038/analysis/statistics.json), [statistics.json](../../../research/experiments/EXP-GEN-0039/analysis/statistics.json), [AGGREGATE-RECHECK.json](../../../research/reports/rq-aggregate-data-provenance-20270102/AGGREGATE-RECHECK.json)

## RQ-5D-004

Im V77-Aufbau tragen reine zusätzliche Koordinaten bei unveränderter Verdrahtung keinen nachgewiesenen Zusatznutzen: 48 gematchte Readressierungsvergleiche waren exakt identisch. Geometrisch neu erzeugte Kanten ändern dagegen die gemessene Strukturmodularität.

**Grenze:** Keine Aussage über lernbare oder dynamisch wirksame Zusatzdimensionen in anderen Architekturen; nur ausgewählte 128/512-Neuronen-Graphen. Begrenzte Autorinterpretation, keine neue EVID.

Quellen: [REVIEW-CAND-V77.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json), [REVIEW-CAND-V77.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json.owner-interpretation.json), [V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

## RQ-5D-001

V77 liefert einen begrenzten Strukturhinweis, keinen generellen Dynamikvorteil: reine Readressierung bei exakt gleicher Verdrahtung war identisch; beim Wechsel der geometrisch erzeugten Kanten änderte sich Modularität. In der getesteten Konstruktion lag 5D unter 2D–4D.

**Grenze:** Die umfassende Frage der Netzwerkdynamik, Lernleistung und 5D-Funktion braucht weitere kontrollierte Experimente; kein pauschales 5D-Urteil. Autor akzeptierte nur den V77-Scope, keine neue EVID.

Quellen: [REVIEW-CAND-V77.json.owner-interpretation.json](../../../research/reports/human-review-20270101/REVIEW-CAND-V77.json.owner-interpretation.json), [V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json](../../../research/reports/human-review-20270101/V77-ORIGINAL-ARCHIVE-TECHNICAL-RECONCILIATION-20270101.json)

