# MHRN — Wissenschaftlicher Einstieg und Leseführung

**Arbeitsrevision vom 30. Dezember 2026 · zur fachlichen Prüfung**

> **Redaktionelle Einordnung 01.01.2027:** Die V38-Zahlen und die nachfolgenden Entwicklungsprioritäten sind der dokumentierte Stand vom 30.12.2026, keine aktuellen Live-Zähler. Neuere begrenzte Beobachtungen und weiterhin offene Grenzen stehen im [gesonderten Nachtrag vom 1. Januar](NACHTRAG_2027-01-01.md). Offizielle Edition 1.8 WIP und Frozen 1.5 bleiben unverändert.

> **Wissenschaftlicher Review-Nachtrag 01.01.2027:** [Forschungssynthese, neun menschliche Entscheidungsereignisse zu acht Paketen und nächste Prüfungen](REVIEW_UND_FORSCHUNGSSYNTHESE_2027-01-01.md). Keine neue EVID-Promotion oder Veröffentlichung.


Eine Forschungsarbeit, zwei Hauptgegenstände: MHRN erforscht lernende spikende neuronale Systeme und die Bedingungen, unter denen überprüfbare Erkenntnisse über ein solches System entstehen. Die Software liefert Instrumente hierfür; ein bestandener Softwaretest ist keine wissenschaftliche Bestätigung einer Hypothese.

Diese neue Leseführung verbindet die vollständige historische Arbeit, die sprachlich überarbeitete zusammenhängende Lesefassung, die Themen, wissenschaftliche Nebenstränge und die aktuelle technische Dokumentation. Der offizielle [Publikationspointer](../CURRENT.md) bleibt **Recursive Epistemics 1.8 WIP**; die [Frozen Baseline 1.5](../FROZEN_V1.5.md) und die frühere [Revisionsstufe vom 29. Dezember](../2026-12-29_recursive-epistemics_revision-candidate/README.md) bleiben erhalten. Diese Arbeitsrevision ist nicht veröffentlicht, nicht extern begutachtet und autorisiert keine neue Versuchsausführung.

![Leselandkarte: drei Wege führen von einem gemeinsamen Einstieg über Forschungsfrage, wissenschaftliche Kapitel oder Softwareinstrumente zu den Originalquellen.](figures/lesewege.svg)

*Abbildung: Redaktionelle Navigation, keine Forschungsrichtung, kein Ergebnisdiagramm.*

## In einer Minute

| Tatsächliche Befunde | Offene Grenze | Nächster entscheidender Schritt |
| --- | --- | --- |
| Definierte Persistenz, Einzelzell-Konformität, Topologie und begrenzte Zeitordnung; kontrollierte CPU-Logikdemo. | Autonomer AND/OR-Erwerb, XOR, genereller 5D-Vorteil, Skalierung, gesamte GPU-Lernsemantik und unabhängige Replikation noch nicht gezeigt. | Die V38-Holds/Abweichungen aufklären, vollständige Baseline abschließen/reviewen; dann [kausal kontrollierte Funktionsprotokolle](ENTWICKLUNG_UND_VALIDIERUNG.md) und separat [P0–P4](EXPERIMENT_FIRST_SPIKE_DEVELOPMENT.md), nur nach jeweiliger tatsächlicher Freigabe. |

**Historischer V38-Stand (30.12.2026):** 115/419 vollständig gemessene/interne technisch geprüfte Archivfälle, 5.808 Rohzeilen und 43/127 reguläre RQs berührt; zusätzlich 73 technische Fälle, 188 eigenständige IDs insgesamt. 231 übrige Fälle einschließlich Teilarchiven und Holds. Damals qualifizierter Scope beendet/gestoppt, keine vollständige Forschungsentscheidung. 0 neue EVID, 0 unabhängige externe/menschliche wissenschaftliche Reviews. [Archivbilanz, tatsächliche Befunde und konkrete nächste Schritte](ARCHIVKAMPAGNE_V38.md).

[Genau begrenzte Befunde](BEFUNDE.md) · [Überblicksmanuskript](MANUSCRIPT.md#zusammenfassung) · [Software starten](../../../README.md#quick-start). Die Zusammenfassung ist keine Neu-Evidenz; negative und ungetestete Ergebnisse bleiben unterschiedlich.

## Drei Lesepfade

| Interesse | Empfohlener Weg | Ergebnis der Lektüre |
| --- | --- | --- |
| **Überblick und allgemein verständlicher Einstieg** | [Zusammenfassung](MANUSCRIPT.md#zusammenfassung) → [Teil I: Fragestellung](MANUSCRIPT.md#i-fragestellung-und-entstehung) → [Teil III: Modell](MANUSCRIPT.md#iii-modell-architektur-und-funktion) → [Befunde](BEFUNDE.md) → [Teil X: Diskussion](MANUSCRIPT.md#x-synthese-und-kritische-diskussion) | Verstehen, was MHRN untersucht, welche Resultate vorliegen und was noch nicht gezeigt wurde. |
| **Wissenschaftliche Lektüre / Manuskript oder Dissertationsgrundlage** | [Vollständig überarbeitete zusammenhängende Lesefassung](MANUSCRIPT.md) I–XI → [Kapitel- und Abschnittsnachweis](KAPITELNACHWEIS.md) → [ungekürzter annotierter Detailband](../2026-12-29_recursive-epistemics_revision-candidate/DETAIL_MANUSCRIPT.md) → [Originalmanuskript 1.8](../2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md) → [Themenregister](THEMENREGISTER.md) und [Literatur](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md) | Argumentation, genaue Frage-/Hypothesen- und EVID-Bindung, sämtliche Originaldetails, Quellen und offene Gegenpositionen nachvollziehen. |
| **Entwicklung, Prüfung und Reproduktion** | [Software-Einstieg](../../../README.md#quick-start) → [Architektur](../../../docs/02-architecture/ARCHITECTURE.md) → [Instrumente/Gate](MANUSCRIPT.md#v-instrumente-zustand-und-technische-verifikation) → [Experimentvertrag](../../specifications/SEED_DATA_CONTRACT.md) → [Independent Replication](../../../INDEPENDENT_REPLICATION.md) → [Original-RQ/H/Claim](THEMENREGISTER.md) | Richtigen, definierten Stand installieren; Status, Messung, Kontrollen und Reproduktionsanforderungen voneinander trennen. |

## Die zusammenhängende Arbeit – elf Teile

| Teil | Inhalt der sprachlich revidierten Lesefassung | Detaileinstieg und Original |
| --- | --- | --- |
| I | [Fragestellung und Entstehung](MANUSCRIPT.md#i-fragestellung-und-entstehung): Warum Ursachen und nicht nur Ausgaben erforscht werden; Autor, Rekonstruktion, Metaphern | [Original I](../2026-09-17_recursive-epistemics_v1.8/parts/01_origin.md) |
| II | [Entwicklung des Forschungsobjekts](MANUSCRIPT.md#ii-entwicklung-des-forschungsobjekts): sechs Wendepunkte und begründete Revisionen | [Original II](../2026-09-17_recursive-epistemics_v1.8/parts/02_genealogy.md) |
| III | [Modell, Architektur und Funktion](MANUSCRIPT.md#iii-modell-architektur-und-funktion): Neuronen, Lernen, 5D-Adressraum, Gedächtnis, Gateway, Körper und Stufen | [Original III](../2026-09-17_recursive-epistemics_v1.8/parts/03_research_object.md) |
| IV | [Empirische Untersuchungen und Befunde](MANUSCRIPT.md#iv-empirische-untersuchungen-und-befunde): Teilstudien A–G, Kontrollen, negative Ergebnisse, abgegrenzter CPU-Demonstrator | [Original IV](../2026-09-17_recursive-epistemics_v1.8/parts/04_empirical_programme.md) |
| V | [Instrumente, Zustand und technische Verifikation](MANUSCRIPT.md#v-instrumente-zustand-und-technische-verifikation): reproduzierbare Zustände, Dashboard, verifizierter Alpha.9-Scope, CPU/CUDA-Grenzen | [Original V](../2026-09-17_recursive-epistemics_v1.8/parts/05_infrastructure.md) |
| VI | [Erkenntnismethode und Fehlerkorrektur](MANUSCRIPT.md#vi-erkenntnismethode-und-fehlerkorrektur): Quellenklassen, Forschungsmodi und prüfbare Prozessinterventionen | [Original VI](../2026-09-17_recursive-epistemics_v1.8/parts/06_epistemology.md) |
| VII | [Quellen, Originalität und Verantwortung](MANUSCRIPT.md#vii-quellen-originalität-und-verantwortung): Herkunftsrollen, wissenschaftliche Attribution, H/C/U-Vektoren und Kontrolle | [Original VII](../2026-09-17_recursive-epistemics_v1.8/parts/07_integrity.md) |
| VIII | [Philosophie, Ethik und Sicherheitsgrenzen](MANUSCRIPT.md#viii-philosophie-ethik-und-sicherheitsgrenzen): Selbst, Autonomie, Unterbrechbarkeit, Wohlergehen unter Unsicherheit | [Original VIII](../2026-09-17_recursive-epistemics_v1.8/parts/08_ethics_safety.md) |
| IX | [Theorie der rekursiven Epistemik](MANUSCRIPT.md#ix-theorie-der-rekursiven-epistemik): getrennte Objekt- und Erkenntniskreisläufe, Methode als Forschungsfrage | [Original IX](../2026-09-17_recursive-epistemics_v1.8/parts/09_recursive_epistemics.md) |
| X | [Synthese und kritische Diskussion](MANUSCRIPT.md#x-synthese-und-kritische-diskussion): belastbare Reichweite, Gegenbefunde, unabhängige Replikation | [Original X](../2026-09-17_recursive-epistemics_v1.8/parts/10_synthesis.md) |
| XI | [Forschungslandschaft und offene Entscheidungen](MANUSCRIPT.md#xi-forschungslandschaft-und-offene-entscheidungen): vollständiges Programm, nächste Prüfungen, prospektiver Gatter-/Aktivitätsstrang | [Original XI](../2026-09-17_recursive-epistemics_v1.8/parts/11_open_landscape.md) |

Über den [Kapitel- und Abschnittsnachweis](KAPITELNACHWEIS.md) ist jede der **340 ursprünglichen Überschriften** direkt zur erhaltenen Quelle und zum neuen Teil verlinkt. Die neue zusammenhängende Lesefassung führt die Argumentation in elf Teilen sprachlich neu aus; sie ersetzt nicht alle über 36.000 Wörter des unveränderten Detailmanuskripts. Die vollständige wissenschaftliche Arbeit ist durch beide Leseebenen und den Quellenapparat erreichbar. Die Prüfschritte für die Vollständigkeit sind in [REVIEW.md](REVIEW.md) ausgewiesen.

## Themen und wissenschaftliche Nebenstränge

Das [Themenregister](THEMENREGISTER.md) führt alle 136 Fragen (127 kanonisch + neun philosophisch), 155 Hypothesen und 19 Claims mit **Originaltext, IDs, Status und direkter Ursprungsquelle**. Dazu gehören die 93 originalen Domain-Bezeichnungen im regulären Register. Die Zuordnung zum Buch ist redaktionelle Orientierung, keine Neufestlegung einer Forschungsrichtung. Das [kanonische Richtungsregister](../../registry/directions.yaml) erwartet weiterhin die autorisierte Liste exakt elf Richtungen (`awaiting_canonical_source`), die noch nicht quellengebunden vorliegt. Die Themenübersicht lässt diese Zuordnung bewusst offen.

### Historische Dissertations- und Theoriegrundlagen

- [Brain-5D Scientific Framework v0.2 und Vorforschung](../2026-09-17_recursive-epistemics_v1.8/PRIOR_WORK_MAP.md): konzeptionelle, mathematische und methodische Vorarbeiten; Repräsentation, Dynamik, Graph, Gedächtnis, Experimentfamilien. Quellennähe und Verfügbarkeit je Artefakt ausgewiesen.
- [KI – Die geliehene Intelligenz, Gesamtpaket 1.0](../2026-09-07_ki-die-geliehene-intelligenz/README.md): integrierte Abhandlung mit originalen drei DOCX-Manuskripten, Methodik, Genealogie, Agency, Kontrolle, Embodiment, Ethik und technischen Fragen. In der dortigen Abhandlung finden sich die originalen Dissertations-/Dissertationsbasis-Dateinamen; die historische Bezeichnung impliziert keinen verliehenen akademischen Grad.
- [Version 1.1](../2026-09-07_ki-die-geliehene-intelligenz_v1.1/README.md) · [Version 1.2](../2026-09-07_ki-die-geliehene-intelligenz_v1.2/README.md) · [Rekursive Epistemik 1.3](../2026-09-08_recursive-epistemics_v1.3/README.md) · [1.4](../2026-09-10_recursive-epistemics_v1.4/README.md) · [Frozen 1.5](../FROZEN_V1.5.md) · [1.6](../2026-09-15_recursive-epistemics_v1.6/README.md) · [1.7](../2026-09-15_recursive-epistemics_v1.7/README.md) · [offizielle 1.8 WIP](../CURRENT.md). Alle Versionen bewahren ihre ursprüngliche Quellen- und Aussagegrenze.
- [Originale bibliografische Quellen](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md), [Quellenindex](../2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md), [Dissertations-/Manuskript-Routing der Registry](../../generated/DISSERTATION_MAP.md). Der generierte Routing-Index ist eine abgeleitete Argumentkarte, keine kanonische Richtungszuordnung.

### Eigenständige Fachbeiträge und weitere Forschungsstränge

| Strang | Vorhandener eigenständiger Text bzw. Ausgangspunkt | Geltungsgrenze |
| --- | --- | --- |
| Research Software | [PAPER-SW-001](../papers/2026-09-20_mhrn-research-software_v0.1/PAPER.md) | Arbeitsfassung, kein empirischer Claim und keine Submission-Freigabe. |
| Topologie und Dynamik | [PAPER-TOPO-001](../papers/2026-09-20_topology-dynamics_v0.1/PAPER.md), PO-005 | DATA-basierte enge Studie; kein 5D-Überlegenheitsclaim, keine externe Replikation. |
| Methoden / rekursive Epistemik | [PAPER-METHOD-001](../papers/2026-09-20_recursive-epistemics-methods_v0.1/PAPER.md), PO-003 | Working paper zur Integrität und Provenienz; prospektive Prozessstudie offen. |
| Semantische Verdichtung | [PO-001](../../paper_offshoots/README.md), [CL-001–003](../2026-09-15_recursive-epistemics_v1.7/STAGE6_CL001_CL003_BALANCE.md) | Kein bestätigter Zusatznutzen gegenüber Raw-Replay im untersuchten Regime. |
| Digitaler Sinn | [PO-002](../../paper_offshoots/README.md), [Gateway-Fragen](../../registry/questions.gateway.yaml) | Kontrollierte Informationsnutzung; kein automatisch erlernter Tool Use. |
| Corrigibility / Post-Objective Transition | [PO-004](../../paper_offshoots/README.md), [Safety-Fragen](../../registry/questions.safety.yaml) | Prospektives Programm, keine bestätigte Safety-Wirkung. |
| Synthetisches Embodiment | [PO-006](../../paper_offshoots/README.md), [Connectome-RQs](../../registry/questions.connectome.yaml) | Kontrollierte Teilfragen; realer Transfer und unabhängige Replikation begrenzt. |

Diese sieben Navigationszeilen (drei konkrete Working-Paper-Objekte, sechs teilweise überlappende Offshoots) stellen keine zusätzlichen akademisch angenommenen Dissertationen dar. Die genaue Autoren-, Publikations- und wissenschaftliche Verantwortung bleibt bei den Originalobjekten.

### Prospektiver zusätzlicher Entwicklungsstrang

[Erster Spike, Rekrutierung und regulierte interne Aktivität](PROSPEKTIVE_AKTIVITAET.md) führt eine zentrale ergänzende Leitfrage und vierzehn kontrollierbare Arbeitsfragen aus, mit biologischen Primärquellen, Negativbedingungen, vorgeschlagener Größenreihe, individuellen Schwellen, getrenntem begrenztem Zell-/Synapsenwachstum, anschließenden sensorischen Kanälen und expliziter Baseline-/Review-Voraussetzung. Keine neue Registry-ID, keine umgedeuteten Ergebnisse oder Freigabe.

### Vollständige neue Experiment- und Entwicklungsentwürfe

- [Experiment vom ersten Spike bis zur späteren Kanalverarbeitung, P0–P4](EXPERIMENT_FIRST_SPIKE_DEVELOPMENT.md): vollständiges vorgeschlagenes mehrstufiges Protokoll mit Ausgangshypothesen, Primärquellen, operationalen Definitionen, Kandidatenparametern, Seed-/Paarplan, Negativkontrollen, Rohdaten-/Statistik- und Qualitätsschritten. `DRAFT_NOT_FROZEN`, nicht ausgeführt.
- [Kritische Lücken und Entwicklungsprotokolle](ENTWICKLUNG_UND_VALIDIERUNG.md): evidence-first Maßnahmen, reward-only CPU AND/OR, eigene XOR- und CUDA-Inferenz-/GPU-Lernsemantikversuche, bestehender unveränderter 5D-Design-Freeze, faire Skalierung und Vergleich gegen externe SNN-Systeme. Getrennte Entwürfe; erst nach vollständiger Aufarbeitung/Ausführung, Integration der V38-Erfahrungen und tatsächlicher Review darf über Installation/Übernahme entschieden werden.
- [V38-Abschlussstand der damals qualifizierten Archivkampagne](ARCHIVKAMPAGNE_V38.md): genaue Zählung, gemessene Kontrollen, historische Endzustands- und tatsächliche Traceabweichungen, Seed-/Quellvertragsblocker, konkrete weitere Arbeitsaufträge. Die [früheren zeitgebundenen Zwischenstände](KAMPAGNENNOTIZ_2026-12-30.md) bleiben erhalten. Keine neue DATA/EVID oder unabhängige wissenschaftliche Reviewentscheidung.

## Stand, Quellen und Benutzung

- [Befundübersicht mit Aussagen und ihren Grenzen](BEFUNDE.md); [aktueller projektspezifischer wissenschaftlicher Status](../../CURRENT_SCIENTIFIC_STATE.md). Die neue technische Baseline und experimentelle Wiederholung sind keine neue EVID-Promotion.
- [Glossar: MHRN-Begriffe und Arbeitsinstrumente](GLOSSAR.md); [Forschungsweg mit sämtlichen bestehenden Fragen](../2026-12-29_recursive-epistemics_revision-candidate/RESEARCH_ROADMAP.md).
- [Software-Release Alpha.9](https://github.com/Thomas-Heisig/MHRN/releases/tag/v0.6.0-alpha.9) und [Software-DOI](https://doi.org/10.5281/zenodo.25792552): versionierte Software, nicht die Monographie-DOI. [Genauer Release-Scope](../../../releases/v0.6.0-alpha.9.json). Reguläre globale Paketdistribution bleibt nicht freigegeben.
- [Dokumentgovernance](../../../docs/00-governance/DOCUMENT_GOVERNANCE.md) · [Forschungsintegritätsgate](../../../docs/05-quality/RESEARCH_INTEGRITY_GATE.md) · [Unabhängige Replikation](../../../INDEPENDENT_REPLICATION.md).

**Im Dashboard:** Der vorhandene Bereich *Entwicklung & Dokumente → Dokumente* erschließt [den Dokumentationsindex](../../../docs/README.md); im Datei-Explorer unter `research/publications/2026-12-30_mhrn-reader-revision/README.md` befindet sich diese Leseführung. Die reguläre Publikationsansicht bleibt bei Edition 1.8, bis eine tatsächlich geprüfte neue Edition aktiviert wird. Diese Textrevision ändert keine UI- oder Laufzeitberechtigung.
