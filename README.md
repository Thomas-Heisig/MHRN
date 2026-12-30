# Multi-Scale Homeostatic Recurrence Network (MHRN)

**A research programme on adaptive recurrent spiking neural systems, causal function and reproducible evidence**

*Mehrskaliges homöostatisches Rekurrenznetzwerk – Forschungsprojekt mit offenen, überprüfbaren Fragestellungen*

[![Release CI](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml)
[![Develop CI](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/Thomas-Heisig/MHRN/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Thomas-Heisig/MHRN?include_prereleases&label=release)](https://github.com/Thomas-Heisig/MHRN/releases)
[![Verified Python 3.13](https://img.shields.io/badge/verified%20installer-CPython%203.13-blue.svg)](scripts/security/pillow_backport/README.md)
[![Publication](https://img.shields.io/badge/publication-1.8_WIP-blue.svg)](research/publications/CURRENT.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0002--9589--1872-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0002-9589-1872)
[![OSF author profile](https://img.shields.io/badge/OSF-author%20profile-2CB9F1?logo=osf&logoColor=white)](https://osf.io/user/p34uq)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-ThomasHeisig%2FMHRN-FFD21E)](https://huggingface.co/ThomasHeisig/MHRN)
<!-- zenodo-doi-badge:start -->
[![DOI](https://zenodo.org/badge/1335973891.svg)](https://zenodo.org/badge/latestdoi/1335973891)
<!-- zenodo-doi-badge:end -->

[Wissenschaftliche Arbeit](#wissenschaftliche-arbeit) · [Leseführung und Gesamtmanuskript](research/publications/2026-12-30_mhrn-reader-revision/README.md) · [Software und Installation](#software-und-installation) · [Unabhängige Replikation](INDEPENDENT_REPLICATION.md) · [Documentation](docs/README.md)

**Kernfrage:** Kann ein rekurrentes spikendes Netz durch eigene adaptive Mechanismen eine nachweisbare Funktion erwerben – und lässt sich ihre tatsächliche Ursache überprüfen? Forschung und Software sind getrennte Gegenstände.

| Was funktioniert? | Was wurde noch nicht gezeigt? | Was ist der nächste Versuch? |
| --- | --- | --- |
| Eng begrenzte Zustands-/Einzelzell-, Topologie- und zeitliche Klassifikationsbefunde; kontrollierte CPU-AND/OR-Demo (fest verdrahtet/Teacher-Pairing); scoped CPU/CUDA-Engineering-Parität. | Autonomer skalarer Gattererwerb, XOR, allgemeiner 5D-Vorteil, reproduzierbarer größerer Funktionsnachweis, vollständiges CUDA-natives Lernen, unabhängige externe Replikation. | V38: konkrete verbleibende Archiv-/Quellen-/Trace-Blocker klären und Baseline vollständig aufarbeiten/reviewen; danach kontrollierte reward-only AND/OR-Akquisition, gematchte 5D-Prüfung und eigener P0–P4-Entwicklungsversuch. Weitere Protokolle erst nach ihren echten Voraussetzungen. |

[Was belegt ist und was scheiterte](research/publications/2026-12-30_mhrn-reader-revision/BEFUNDE.md) · [Konkrete nächste Entwicklungsprotokolle](research/publications/2026-12-30_mhrn-reader-revision/ENTWICKLUNG_UND_VALIDIERUNG.md) · [P0–P4-Experimententwurf](research/publications/2026-12-30_mhrn-reader-revision/EXPERIMENT_FIRST_SPIKE_DEVELOPMENT.md) · [Installieren (verifizierter Alpha.9-Scope)](#quick-start)

**Archivkampagne V38 (30.12.):** 115/419 eindeutige Archivfälle vollständig gemessen und intern technisch geprüft (5.808 Rohzeilen), 43/127 reguläre RQs berührt; weitere 73 technische Fälle, insgesamt 188 eigenständige IDs bearbeitet. 231 übrige IDs enthalten Vergleichslinks, Metadaten-/Teil-/Stoppfälle und Holds. **0 neue EVID, 0 unabhängige externe/menschliche wissenschaftliche Reviews.** Aktuell qualifizierter Scope abgeschlossen bzw. gestoppt; nicht alle Experimente erledigt. [V38-Befunde, divergierende Messungen und konkrete nächste Schritte](research/publications/2026-12-30_mhrn-reader-revision/ARCHIVKAMPAGNE_V38.md).

**Offizieller Stand:** Software Alpha.9, wissenschaftliche Edition 1.8 WIP. Neuverfasste Lesefassung und weitere Protokolle = redaktioneller Development-Entwurf, nicht die laufende Software, keine ausgeführten neuen wissenschaftlichen Versuche. Kein Installieren/Umschalten, Merge oder Release des Entwicklungsbereichs vor vollständiger Aufarbeitung/Ausführung der noch offenen Versuche, tatsächlichem Review und Integration ihrer Erkenntnisse. English readers: [orientation](#english-orientation).

## Wissenschaftliche Arbeit

Kann ein rekurrentes spikendes neuronales Netz durch seine **eigenen** Lernmechanismen eine definierte Funktion erwerben, und wie lässt sich die dafür tatsächlich ursächliche Komponente feststellen? MHRN verbindet zeitabhängige neuronale Dynamik, Rekurrenz, lokale synaptische Plastizität, Homöostase, strukturelle Änderung, persistente Zustände und kontrollierte sensorisch-motorische Schnittstellen. Die wissenschaftliche Arbeit untersucht zugleich, wie Quellen, Experimentplanung, KI-Unterstützung, Gegenbefunde, menschliches Urteil und unabhängige Replikation zu überprüfbaren Erkenntnissen führen können. Dieser zweite Strang wird in *Recursive Epistemics / Rekursive Epistemik* entwickelt.

Das Ziel ist **weder** eine behauptete AGI, Bewusstsein oder biologische Gleichwertigkeit **noch** eine bestätigte allgemeine Überlegenheit der 5D-Organisation. Auch eine autonom erworbene logische Funktion wurde noch nicht nachgewiesen. Die Frage lautet immer, welche konkrete Aussage eine kontrollierte Untersuchung tatsächlich trägt.

### Leselandkarte und Forschungsthemen

![Leselandkarte: vom zentralen Einstieg zu einem Überblick, wissenschaftlicher Lektüre oder Software und Reproduktion.](research/publications/2026-12-30_mhrn-reader-revision/figures/lesewege.svg)

| Lesepfad | Was Sie hier finden |
| --- | --- |
| **20-minütige Orientierung** | [Fragestellung, Themen und Leseführung](research/publications/2026-12-30_mhrn-reader-revision/README.md), [Zusammenfassung](research/publications/2026-12-30_mhrn-reader-revision/MANUSCRIPT.md#zusammenfassung), [tatsächliche Befunde und Grenzen](research/publications/2026-12-30_mhrn-reader-revision/BEFUNDE.md) |
| **Wissenschaftliche Gesamtdarstellung** | [Neu formulierte, zusammenhängende Lesefassung in elf Teilen](research/publications/2026-12-30_mhrn-reader-revision/MANUSCRIPT.md), [Nachweis aller 340 Originalabschnitte](research/publications/2026-12-30_mhrn-reader-revision/KAPITELNACHWEIS.md), [ungekürzter annotierter Detailband](research/publications/2026-12-29_recursive-epistemics_revision-candidate/DETAIL_MANUSCRIPT.md), [offizielles 1.8-WIP-Original](research/publications/CURRENT.md), Quellen und Originaltexte |
| **Forschungsfragen, Dissertationsthemen und Papers** | [Alle 136 Fragen, 155 Hypothesen und 19 Claims im Originalwortlaut](research/publications/2026-12-30_mhrn-reader-revision/THEMENREGISTER.md) mit 93 Originaldomains, genaue [Forschungsroadmap](research/publications/2026-12-29_recursive-epistemics_revision-candidate/RESEARCH_ROADMAP.md), [historische Dissertations-/Theoriegrundlagen und aktuelle eigenständige Fachbeiträge](research/publications/2026-12-30_mhrn-reader-revision/README.md#historische-dissertations--und-theoriegrundlagen) |
| **Entwicklung, Prüfung, Reproduktion** | [Glossar und Instrumente](research/publications/2026-12-30_mhrn-reader-revision/GLOSSAR.md), [Software-Einstieg](#software-und-installation), [Research Integrity Gate](docs/05-quality/RESEARCH_INTEGRITY_GATE.md), [Independent Replication](INDEPENDENT_REPLICATION.md) |

Die Lesefassung und die Leseindizes vom 30. Dezember 2026 bilden einen gesonderten **redaktionellen Revisionsentwurf zur Prüfung**, keine neue veröffentlichte Edition. Sie führen alle elf Teile sprachlich und argumentativ neu aus. Sämtliche Originalabschnitte und Forschungsziele bleiben über den vollständigen Detailband, den Abschnittsnachweis und die ursprünglichen Quellen zugänglich. Der [Forschungsindex](research/README.md) bleibt die kanonische Einstiegshilfe zu Primärregistern, Protokollen und Definitionen. Die autoritativ zuzuordnende Liste von elf Forschungsrichtungen ist im [Richtungsregister](research/registry/directions.yaml) weiter `awaiting_canonical_source`; elf Buchteile oder Artikelgruppen werden nicht als Ersatz ausgegeben.

### Modell und Fragestellungen

Die 127 regulär registrierten und neun gesonderten philosophischen Fragen bilden einen langen Forschungsweg, nicht 136 abgeschlossene Experimente. Gegenstand sind unter anderem Einzelneuronen und zeitliche Dynamik, Lernen/Homöostase, Geometrie und Graphstruktur, Gateways und digitaler Sinn, Gedächtnis und Weltmodelle, Embodiment und Integration, Rechenbeschleunigung, KI-unterstützte Erkenntnismethode sowie Normen, Ethik und Sicherheitsgrenzen. Die [Quellregister](research/registry/) und [Protokolle](research/protocols/) bleiben autoritativ für jeden Wortlaut und Status.

Eine wichtige Unterscheidung ist diejenige zwischen **fünfkoordinatigem Adressraum**, tatsächlich materialisiertem Netzgraphen (Konnektivität, Gewichte, Verzögerungen, Budget) und zeitabhängiger Dynamik bzw. gelernter Funktion. Keine allgemeine Leistungsbehauptung folgt aus der Anzahl der Koordinaten. Mit kontrollierten Interventionen lassen sich z. B. Rekurrenz, Kopplung, Topologie, Homöostase, Lernen und Feedback gegen passende vergleichbare Bedingungen testen.

```text
Definierter Input / Umgebung
          ↓
  Encoder und Gateway
          ↓
  Rekurrenter neuronaler Kern
  (Zustände, Ereignisse, Gewichte,
   Plastizität und Regulation)
          ↓
  Festgelegter Ausgabedecoder ← getrennt definierte Rückkopplung
          ↓
  Beobachtung, kontrollierte Auswertung, Review

  Externe Sprachmodelle/Werkzeuge: gesonderte Schnittstellen,
  deren Leistungen dem neuronalen Kern nicht zugerechnet werden.
```

### Was wurde tatsächlich gefunden?

| Untersuchung | Begrenzter Befund | Entscheidende Einschränkung |
| --- | --- | --- |
| Zustand und Restore | `EXP-DET-0001` / `EXP-STOR-0001`, historische Restart-/Restore- und B5D-Roundtrip-Verträge | Zwei zugrunde liegende Versuchslinien; wiederholte EVID 01–16 sind keine 16 unabhängigen Studien. |
| [Einzelneuron](research/registry/evidence/EVID-2026-18.json) | Eng definierte Izhikevich/LIF-Verträge gegen externe Referenz auf frischen Seeds intern repliziert | Historisch negativer freie-Trajektorie-Befund bleibt; keine externe Autorereplikation oder biologische Gleichwertigkeit. |
| [Topologie](research/registry/evidence/EVID-2026-19.json) | Sechs Topologien, 64 Neuronen/246 Kanten, 20 gepaarte frische Seeds: enger Ausbreitungs-/Latenzbefund | Keine allgemeine 5D-Überlegenheit; Nullkontraste und Sättigung erhalten. |
| [Zeitordnung](research/registry/evidence/EVID-2026-20.json) | Sechs Neuronen/vier Synapsen, zwei Kanäle, 120 Läufe: Median Forward/Reverse 1,0 intakt gegenüber 0,0 bei zerstörter Kanalidentität | Kleines azyklisches Netz, eingefrorener Decoder; keine autonom erworbene Funktion oder allgemeines zeitliches Schlussfolgern. |
| [Semantisches Replay](research/publications/2026-09-15_recursive-epistemics_v1.7/STAGE6_CL001_CL003_BALANCE.md) | CL-002 und CL-003 bestätigen keinen Zusatznutzen gegenüber matched raw replay; CL-003 84 Läufe und [Human Review](research/experiments/EXP-S6-SEM-CL-003/results/results.json.review.json) | `accepted_as_interpretation`, DATA-only; weder akzeptierte EVID noch generelle Widerlegung von Kompression. |
| Stärkere Geometrie-/Effizienzfragen | Vorherige Prüfung für spezifischen 5D-Claim ungeeignet; Recruitment-Matching-Kalibrierung für Effizienz nicht erfüllt. | Stärkere Hypothese ungetestet, nicht widerlegt. |

[Current Scientific State](research/CURRENT_SCIENTIFIC_STATE.md) und [EVID-Akten](research/registry/evidence/) enthalten die tatsächlichen Entscheidungen (19 erhaltene EVID-Datensätze; EVID-2026-17 retired). [Vollständigere Befundübersicht](research/publications/2026-12-30_mhrn-reader-revision/BEFUNDE.md): interne Wiederholung, DATA-only, Null-/Gegenbefunde, technische Demonstrationen und offene Forschung getrennt. Stage 0 (92,5 %) und Stage 1 (85 %) bezeichnen eng definierte Projektreife, keine Messung geistiger Fähigkeiten.

Der vorhandene [kleine native CPU-Logikdemonstrator](scripts/examples/native_logic/README.md) zeigt fest verdrahtetes Verhalten und kontrolliertes Teacher-Pairing, einschließlich echter Negativkontrollen. Alle vier Eingabekombinationen waren im Training; die Wiederholungen sind nicht gleich vielen unabhängigen Initialisierungen. Noch keine autonom erworbene Logik, kein XOR- oder EVID-Nachweis.

### Wie geht es wissenschaftlich weiter?

Die vollständige bisherige Baseline, ihre offenen Archiv-/Quellen-/Vertragsfälle und ihr Review haben Vorrang. Der derzeit qualifizierte V38-Scope endete mit echten Positiv-, Null-, Negativ- und Divergenzbefunden und einer sachlich begründeten Pause, nicht mit vollständiger Lösung aller Fragen. [Die sechs konkreten offenen Arbeitsaufträge](research/publications/2026-12-30_mhrn-reader-revision/ARCHIVKAMPAGNE_V38.md#3-warum-die-derzeit-qualifizierte-ausführung-pausiert-und-was-konkret-folgt) beginnen mit TIME002-77, historischer Source-/Runtime- und Rohdatenbindung, nicht neuen ungebundenen Läufen. Neue Modelländerungen werden davon getrennt. Danach sollen zusätzliche prospektive Fragen zur erlernbaren AND/OR-Funktion – mit voneinander getrennten Trainings-/Testbedingungen und unabhängigem Decoder – und ein davon abgegrenzter [Entwicklungsstrang zum ersten Spike, Rekrutierung und regulierter innerer Aktivität](research/publications/2026-12-30_mhrn-reader-revision/PROSPEKTIVE_AKTIVITAET.md) ausgearbeitet werden. Dieser enthält vierzehn prüfbare Vorschläge, darunter individuell definierte Spike-Schwellen, Größe/Dichte, Stimulation versus Sham/keine Eingabe, regulierte endogene Aktivität, Plastizität, begrenztes Zell- und Synapsenwachstum, erst später zugeführte spezifische sensorische Kanäle, deren kontrollierte Fusion und kausale Funktionsprüfung. Keine biologische Erstimpulsbehauptung, keine neue kanonische Registry-ID oder präregistrierte Ausführung. Ein späterer XOR-Test bzw. CUDA-Inferenz folgt nur bei ausreichender vorangehender Prüfung.

Existing [gateway plasticity protocol](research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json) tests reward-weighted event acceptance, not Boolean output. Its [freeze record](research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json) remains authoritative. The existing research questions, experiment contracts and historical records remain unchanged.

```text
Registrierte Frage/Hypothese → gültige Präregistrierung und Source-Freeze
→ definierte Durchführung → tatsächliche, gültige DATA mit Provenienz
→ Analyse einschließlich Null-/Negativbefunden → menschliches Review
→ ausdrückliche EVID-Entscheidung → begrenzter Claim / unabhängige Replikation
```

Technische Tests und nachgewiesene Hardwarekompatibilität sind notwendige, aber nicht ausreichende Voraussetzungen für wissenschaftliche Reife. [Seed-DATA-Vertrag](research/specifications/SEED_DATA_CONTRACT.md), [Integrität und Attribution](research/INTEGRITY_AND_ATTRIBUTION.md) und [Dokumentgovernance](docs/00-governance/DOCUMENT_GOVERNANCE.md). AI unterstützt Code, Recherche, Kritik, Testentwurf und Redaktion. AI-Ausgaben sind keine formale Autorschaft, Quellenautorität oder Evidenzentscheidung. Thomas Heisig trägt die wissenschaftliche und Publikationsverantwortung.

### Was noch fehlt und was konkret entwickelt werden soll

[Auf empirische Resultate ausgerichteter Entwicklungsfahrplan](research/publications/2026-12-30_mhrn-reader-revision/ENTWICKLUNG_UND_VALIDIERUNG.md): Primär autonomer(er) reward-only CPU-Funktionserwerb mit negativen Kontrollen, danach XOR, skalierbare gematchte 5D-Untersuchungen, echte eingefrorene CPU/CUDA-Inferenz, vollständige native CUDA-Lernsemantik, faire Aufgaben-/Ressourcenvergleiche gegen Brian2, BindsNET, SpikingJelly und Norse und tatsächliche externe Replikation. Keine neue breite Taxonomie; bestehende Forschungsziele bleiben vollständig. Der neue [P0–P4-Experimententwurf](research/publications/2026-12-30_mhrn-reader-revision/EXPERIMENT_FIRST_SPIKE_DEVELOPMENT.md) formuliert Erstaktivität, regulierte Selbsterhaltung, Wachstum und spätere Kanäle als vollständiges vorgeschlagenes kontrolliertes Experiment mit Seed-/Mess-/Negativregeln. Alles im separaten, noch nicht eingefrorenen Entwicklungsbereich. Der V38-Abschluss der aktuell qualifizierten Ausführung ist keine Freigabe: offene Fälle/Holds zuerst sachlich aufarbeiten, ausstehende Versuche durchführen und tatsächlich reviewen, Erkenntnisse integrieren. Kein frühzeitiges Installieren oder Übernehmen in den laufenden Main-Stand.

[Aktuelle V38-Archivbilanz](research/publications/2026-12-30_mhrn-reader-revision/ARCHIVKAMPAGNE_V38.md) und [erhaltene frühere technische Zwischenstände](research/publications/2026-12-30_mhrn-reader-revision/KAMPAGNENNOTIZ_2026-12-30.md) zeigen echte Kontrollen, Nullbefunde und Divergenzen, einschließlich unterschiedlicher historischer Enddigests, zwei tatsächlicher TIME002-Traceabweichungen, des Seed-Vertragsmismatches und fehlenden 5D-Vorteils. Keine neue wissenschaftliche Evidenz oder unabhängige Reviewentscheidung.

### Publikationen und Zitierweise

<!-- publication-current-1.8 -->
Die wissenschaftliche Arbeitsfassung ist *Recursive Epistemics / Rekursive Epistemik*, **Edition 1.8 WIP**. Die neue Leseführung ist noch nicht die offizielle Edition, keine angenommene Dissertation, keine externe Peer-Review-Bestätigung und keine Evidenzentscheidung.

Publication lineage: 1.8 current WIP → 1.7 predecessor → 1.5 frozen empirical baseline.

- [Aktuelle Ausgabe samt Zitierhinweisen](research/publications/CURRENT.md), [alle Publikationen und Vorgänger](research/publications/README.md), [Frozen 1.5](research/publications/FROZEN_V1.5.md).
- [Originale Quellen](research/publications/2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md), [Literatur](research/publications/2026-09-17_recursive-epistemics_v1.8/REFERENCES.md), [historische Vorarbeiten](research/publications/2026-09-17_recursive-epistemics_v1.8/PRIOR_WORK_MAP.md), [Claim-Ledger und sieben Syntheseclaims](research/publications/2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md).
- Drei separate Working Papers: [Software](research/publications/papers/2026-09-20_mhrn-research-software_v0.1/PAPER.md), [Topologie und Dynamik](research/publications/papers/2026-09-20_topology-dynamics_v0.1/PAPER.md), [Methoden und rekursive Epistemik](research/publications/papers/2026-09-20_recursive-epistemics-methods_v0.1/PAPER.md); weitere sechs [Paper-Offshoots](research/paper_offshoots/README.md) als Planungen, keine angenommenen Publikationen.
- [Independent Replication](INDEPENDENT_REPLICATION.md): Einladung zur unabhängigen Reproduktion einschließlich gescheiterter oder negativer Ergebnisse.

## Software und Installation

MHRN ist offene experimentelle Forschungssoftware, kein fertiges medizinisches, pädagogisches, allgemeines intelligentes oder autonomes System. Sie implementiert unterschiedliche modellgebundene neuronale Dynamiken, Ereignis-/Tick-/Hybrid-Ausführung, Zustände, kontrollierte Plastizität und Regulation, Netztopologie, persistente Zustände, optionale Sensorik-/Umgebungsanbindung, Dashboards, Audit- und Experimentvorbereitungsinstrumente. Implementierung und validierte Reichweite sind im [Architekturvertrag](docs/02-architecture/ARCHITECTURE.md) und in der [kanonischen Dokumentation](docs/README.md) beschrieben.

### Version und tatsächlicher Installationsumfang

| Gegenstand | Verifizierter Stand und Grenze |
| --- | --- |
| Veröffentlichter Software-Stand | [v0.6.0-alpha.9](https://github.com/Thomas-Heisig/MHRN/releases/tag/v0.6.0-alpha.9), Tag-Commit `cd2f242636b85256c2de35467c7a684fa70f7309`, source/native-installer pre-release. [Genaue Releaseakte](releases/v0.6.0-alpha.9.json). |
| Source-Freeze und technische Baseline | `cfa75d5150309a6ddc82463ab3d9275d1241f11e` mit 2.459 passed/69 begründet skipped/0 failed und A22/B24/C17. [CI 52743454679](https://github.com/Thomas-Heisig/MHRN/actions/runs/52743454679), [Verification Refresh 52745612768](https://github.com/Thomas-Heisig/MHRN/actions/runs/52745612768), [Post-Main 52749540271](https://github.com/Thomas-Heisig/MHRN/actions/runs/52749540271). Diese Zahlen gehören zur exakten Release-Provenienz, nicht zu jedem späteren Develop-Commit. |
| Sicherheitsgebundene Installation | CPython **3.13**, Linux x86-64 oder Windows amd64, passendes Entwicklungswerkzeug, verifizierter lokaler Pillow-Backport `13.0.0+mhrn.cve2026137940.1` mit unverändertem übrigen Wheel-Payload. [Genaue Anleitung](scripts/security/pillow_backport/README.md). |
| Nicht freigegeben | Reguläre globale stock-wheel/PyPI-Distribution, ungeprüfte Plattformen/Interpreter, beliebige Software- oder Experimentausführung. Status `not_ready` für die nicht eingeschränkte Distribution. Der allgemeine Python-Metadatenbereich ist keine Freigabe für eine gewöhnliche Installation. |

MHRN wird bewusst nicht durch eine unsichere Pillow-Installation, einen Versions-Spoof oder einen pauschalen Security-Waiver gestartet. Bei jeder Einrichtung muss die tatsächliche installierte native Erweiterung überprüft werden. Nach einem offiziell veröffentlichten und verifizierten Fix kann der Release-Prozess diese Einschränkungen neu bewerten; die unten stehende Anleitung gilt für den **getaggten Alpha.9-Stand**.

### Quick start

**Voraussetzungen:** CPython 3.13 für die Architektur des Betriebssystems; Linux mit passendem C-Compiler, Python-Headern, `patch` und `readelf`, Windows x64 mit den zum Interpreter passenden MSVC C++ Build Tools (Developer PowerShell). Git, Netzwerkzugang zum exakten benötigten Quellcode/Wheel und ausreichender lokaler Speicher. CPU ist der einfachste Einstieg. Die [native Installer-Anleitung und Kalibrierung](scripts/security/pillow_backport/README.md) bindet das tatsächliche ursprüngliche Wheel, den verifizierten Upstream-Sicherheitspatch, Build und installierten Payload. Kein reguläres `pip install .` mit stock Pillow.

Linux x86-64 (Bash, exakte 3.13-Version wie in der Installer-Anleitung, lokale isolierte Umgebung):

```bash
set -e
git clone --branch v0.6.0-alpha.9 --single-branch https://github.com/Thomas-Heisig/MHRN.git
cd MHRN
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade "pip>=26.2"
export BACKPORT="$(mktemp -d)"
python -I scripts/security/pillow_backport/calibrate.py install --output "$BACKPORT"
export PIP_CONSTRAINT="$BACKPORT/pillow-constraint.txt"
python -m pip install -e ".[dev]" pip-audit
python -I scripts/security/pillow_backport/calibrate.py verify --output "$BACKPORT"
python -m src.main --config configs/poc_alpha5_live.yaml --dashboard-host 127.0.0.1 --dashboard-port 8767
```

Windows amd64 (Developer PowerShell, vorhandener passender CPython-3.13-Interpreter):

```powershell
git clone --branch v0.6.0-alpha.9 --single-branch https://github.com/Thomas-Heisig/MHRN.git
if ($LASTEXITCODE -ne 0) { throw "Git clone failed" }
cd MHRN
py -3.13 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "Python 3.13 venv failed" }
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade "pip>=26.2"
if ($LASTEXITCODE -ne 0) { throw "Secure pip upgrade failed" }
$env:BACKPORT = Join-Path $env:TEMP ("mhrn-pillow-" + [guid]::NewGuid().ToString())
python -I scripts/security/pillow_backport/calibrate.py install --output $env:BACKPORT
if ($LASTEXITCODE -ne 0) { throw "Frozen Pillow installation failed" }
$env:PIP_CONSTRAINT = Join-Path $env:BACKPORT "pillow-constraint.txt"
python -m pip install -e ".[dev]" pip-audit
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
python -I scripts/security/pillow_backport/calibrate.py verify --output $env:BACKPORT
if ($LASTEXITCODE -ne 0) { throw "Frozen Pillow verification failed" }
.\start.ps1 -DashboardHost 127.0.0.1
```

Der lokale direkte Python-Start ist in beiden Systemen möglich. Nur auf demselben Host im Browser <http://127.0.0.1:8767/> öffnen, wenn dieser Port frei ist; die Windows-Startkonfiguration zeigt den tatsächlichen gewählten Port. Das Dashboard startet idle: eine Simulation erfordert bewusste Bedienung; Forschungsruns erfordern zusätzlich gültige Protokolle und Freigabe. Der Windows-Wrapper kann sonst eine LAN-Bindung wählen. **Operator-, Forschungs- und Dateiverwaltungsbereiche nicht direkt ins öffentliche Internet exponieren.** [Dashboard-Anleitung](docs/03-dashboard/DASHBOARD.md), [Launcher](scripts/mhrn_launcher.py), [Sicherheitsregeln](SECURITY.md). Diese redaktionelle Revision startet keine Prozesse.

### Dashboard, Modellwerkstatt und Instrumente

Die aktuelle Bedienoberfläche ist nach tatsächlichen Aufgabenbereichen gegliedert; die wissenschaftlichen Register, Beobachtung, Zustands-/Modellwerkzeuge, Entwicklung/Dokumente, funktionalen Labore und die Kontrollbereiche sind erreichbar. Die [Sidebar-/Route-Beschreibung](docs/03-dashboard/DASHBOARD.md) erklärt die vorhandenen Funktionen, nicht eine vermutete Freigabe. Der Publikationsviewer folgt weiterhin dem unveränderten `research/publications/catalog.json`, d. h. der wissenschaftlichen 1.8-WIP-Ausgabe; der neue Redaktionsentwurf ist über die Dokumentation bzw. den Datei-Explorer erreichbar. PAN, Izhikevich, Open-loop/Closed-loop, Builder, Sandbox und verschiedene Explorationsinstrumente bleiben getrennte Funktions- und Prüfbereiche. Die internen Paket-/Dateinamen `mhrn_playground` und `docs/playground` sind keine pauschale Abwertung aktiver Funktionen.

- [PAN-Architektur](docs/playground/PAN_COMPLETE_ARCHITECTURE.md), [vorhandene Labordokumentation](docs/playground/), [kanonische Backendverträge](docs/canonical/README.md). Python-Integration vorhandener Sandbox: `from mhrn_playground import Playground`. Experimentelle Werkstattfunktionen und anpassbare Modelle sind nicht automatisch wissenschaftlich freigegeben.
- [PAN night run](docs/playground/PAN_NIGHT_RUN.md) beschreibt eine mögliche ressourcenintensive, nichtkanonische Arbeitsweise mit Checkpoints; keine automatische DATA oder EVID. Eine Beobachtung kann erst als `DRAFT_IDEA_NOT_PREREGISTERED` in eine spätere Forschungsidee eingehen.
- [Physischer Hardware-Akzeptanzbericht](docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json): tatsächliche RTX-3060-Prüfungen Wave-4 D1/D2, Builder D3c-Bridge, FE-3 eingefrorener Umweltschnitt. [CUDA-Backendvertrag](docs/canonical/CUDA_BACKEND.md) trennt exakte Ereignisparität, kontinuierliche Zustandstoleranz und kausale Umgebungstrajektorie. Die volle Rekurrenz-/Lernmatrix und gemessene Speedups bleiben unbewiesen; CUDA-Plastizität `NON_CANONICAL_DRAFT` / `ALIGNMENT_PENDING`. Register-native Kernel, PTX-Gate-Implementierung, Dynamic Parallelism und Zielprofile sind kein bestätigter Benchmark.

### Verify, extend and reproduce

In der **gleichen** verifizierten Umgebung mit aktivem `PIP_CONSTRAINT` können Entwickler die vorhandenen Prüfroutinen ausführen. Für die opt-in Tests gelten jeweils die konkreten Ressourcen-, Hardware- und Freigabeverträge. Nicht markierte Tests sind technische Regressionen, keine Durchführung eines kanonischen wissenschaftlichen Protokolls.

```bash
python -m pytest -m "not slow"
python -m mypy src/
python -m pyright
python -m black --check src tests scripts
python -m ruff check src tests scripts
python -m pre_commit run --all-files
```

Optional: `python -m pytest -m "slow"` für den ausdrücklich passenden langsamen Testumfang, `python -m pip install -e ".[empirical]"` für Brian2 2.10.1 (gleiche Constraint, anschließende native Verifikation). Weitere Browser-, Analyse-, Dokumentations- und Hardwareabhängigkeiten siehe [`pyproject.toml`](pyproject.toml). CI-Status gilt nur für den tatsächlich geprüften Source-/Environment-Scope. [Unabhängige Replikation](INDEPENDENT_REPLICATION.md) erläutert, wie wissenschaftliche Versuchsergebnisse sinnvoll reproduziert werden.

### Repository and contribution workflow

| Bereich | Inhalt |
| --- | --- |
| `src/`, `configs/` | SNN-Laufzeit, Modellregeln, Regulation, Struktur, persistente Zustände und Referenzkonfigurationen |
| `docs/` | Architektur, Anleitungen, Operator-UI/API, Qualitätsverträge, Roadmaps und Releasegeschichte |
| `research/` | RQ/H/Claims, Protokolle, Experimente, DATA/EVID, Literatur, Reviews, Publikationen und Wege unabhängiger Replikation |
| `tests/`, `scripts/` | tatsächliche Regressionen, Verifikations-, Review- und Generierungswerkzeuge, geeignete technische Beispiele |
| `releases/` | versionsgebundene Release- und Installationsprovenienz; kein Ersatz für wissenschaftliche Befunde |

`develop` ist der Integrationszweig; geprüfte `release/*`-Branches fördern definierte Zustände nach `main`. Keine direkten ungesicherten Main-Rewrites. [Branching Policy](docs/00-governance/BRANCHING_AND_RELEASE_POLICY.md), [CONTRIBUTING](CONTRIBUTING.md), [Engineering Roadmap](docs/08-roadmap/ROADMAP.md), [Research Roadmap](docs/08-roadmap/RESEARCH_ROADMAP.md), [Scientific Maturity Roadmap](docs/08-roadmap/SCIENTIFIC_MATURITY_ROADMAP.md), [CHANGELOG](CHANGELOG.md). Meldungen über unerwartetes Verhalten, negative Resultate und unabhängiger Replikation sind über [GitHub Issues](https://github.com/Thomas-Heisig/MHRN/issues) erwünscht.

## Research identity and open-science routes

| Referenz | Gegenstand |
| --- | --- |
| Source | [Thomas-Heisig/MHRN](https://github.com/Thomas-Heisig/MHRN); dokumentierte Branch-/Release-Historie |
| Software archive | [Alpha.9](https://zenodo.org/records/25792552), [versionsgebundene DOI 10.5281/zenodo.25792552](https://doi.org/10.5281/zenodo.25792552), [Konzept-DOI 10.5281/zenodo.22860682](https://doi.org/10.5281/zenodo.22860682); historische Alpha.8/[DOI](https://doi.org/10.5281/zenodo.23437187), [Releaseakte](releases/v0.6.0-alpha.8.json) und [Alpha.7 DOI](https://doi.org/10.5281/zenodo.23138847) |
| Wissenschaftliche Autorität | [aktuelles Manuskript](research/publications/CURRENT.md), [Publikations-CITATION.cff](research/publications/2026-09-17_recursive-epistemics_v1.8/CITATION.cff). Separate Manuskript-DOI noch pending; keine Software-DOI als Ersatz. |
| Research data | [Rolling research-data mirror](https://huggingface.co/datasets/ThomasHeisig/MHRN-Research-Data), kein eingefrorener experimentbezogener DOI-Deposit. |
| Researcher identity | Thomas Heisig, [ORCID 0009-0002-9589-1872](https://orcid.org/0009-0002-9589-1872); [OSF-Autorenprofil](https://osf.io/user/p34uq) (kein öffentliches MHRN-OSF-Projekt verifiziert) |
| Public mirrors | [Hugging Face source mirror](https://huggingface.co/ThomasHeisig/MHRN), [Public dashboard Space](https://huggingface.co/spaces/ThomasHeisig/MHRN-Space); Spiegel/Demo nicht gleich Operator-Freigabe oder bestätigte wissenschaftliche Replikation |

[CITATION.cff](CITATION.cff) · [OPEN_SCIENCE.md](OPEN_SCIENCE.md) · [Research network registry](research-network-registry.json) · [Document governance](docs/00-governance/DOCUMENT_GOVERNANCE.md) · [Privacy](PRIVACY.md) · [Public imprint](public_imprint.json) · [Project identity](project_identity.json) · [Naming](NAMING.md).

## English orientation

MHRN investigates adaptive recurrent spiking networks and the causal attribution of acquired function. Its separate epistemic research axis examines provenance, experimental integrity, AI-assisted work, negative findings, human judgement and independent replication. The current scientific working edition is *Recursive Epistemics* 1.8. The distinct German editorial revision linked above provides an eleven-part continuous narrative, a complete source crosswalk, preserved full-detail manuscript and all original questions, hypotheses and claims; it does not replace the current publication. Start with the [reader guide](research/publications/2026-12-30_mhrn-reader-revision/README.md), [scientific state](research/CURRENT_SCIENTIFIC_STATE.md) and [independent replication invitation](INDEPENDENT_REPLICATION.md).

The published **software** pre-release Alpha.9 has a limited, source-bound native-installer contract on CPython 3.13, Linux x86-64 and Windows amd64. Follow the [security contract](scripts/security/pillow_backport/README.md) and [Quick start](#quick-start). Ordinary unrestricted package distribution is not ready. Passing engineering tests, a working simulation, a DOI or controlled hardware parity do not demonstrate autonomous learning, AGI, biological equivalence or consciousness. Anyone reproducing a specific scientific result should cite its immutable source, protocol and DATA/EVID records rather than a rolling README.

## License

MHRN software is provided under the [MIT License](LICENSE). External dependencies, quotations, source material and research artefacts retain their documented attribution and applicable rights; see [third-party notices](THIRD_PARTY_NOTICES.md). Cite exact software via [CITATION.cff](CITATION.cff) and distinguish it from the scientific manuscript and individual frozen dataset.
