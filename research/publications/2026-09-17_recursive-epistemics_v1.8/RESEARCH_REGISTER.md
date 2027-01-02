# Forschungsfragen, Hypothesen und Claims — Registry-Projektion

Die Originalobjekte werden vollständig und ohne Statusänderung wiedergegeben. RQ-, Hypothesen- und Claim-Status bleiben getrennt. Fehlende Zuordnungen werden nicht erfunden.

## CLAIM-5D-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/2`.

```json
{
  "id": "CLAIM-5D-001",
  "claim": "Die fünfdimensionale Organisation verbessert die Robustheit gegenüber lokalen Strukturverlusten.",
  "research_question": "RQ-5D-001",
  "hypothesis": "H-5D-001-A",
  "evidence": [],
  "experiments": [],
  "sources": [],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "dimensional_ablation",
    "damage_experiment",
    "statistical_replication"
  ],
  "minimum_runs": 30,
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## CLAIM-5D-002

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/3`.

```json
{
  "id": "CLAIM-5D-002",
  "claim": "5D-Netzwerke zeigen eine höhere Informationskapazität als niedrigdimensionale Netzwerke gleicher Neuronenzahl.",
  "research_question": "RQ-5D-004",
  "hypothesis": "H-5D-004-A",
  "evidence": [],
  "experiments": [],
  "sources": [],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "information_capacity_measurement",
    "dimensional_ablation",
    "statistical_replication"
  ],
  "minimum_runs": 20,
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## CLAIM-AIR-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/7`.

```json
{
  "id": "CLAIM-AIR-001",
  "claim": "Ein standardisiertes ResearchPacket verbessert die Identifikation vorab definierter methodischer Fehler gegenüber einem unstrukturierten Experimentbericht.",
  "research_question": "RQ-AIR-001",
  "hypothesis": "H-AIR-001-A",
  "evidence": [],
  "experiments": [],
  "sources": [],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "structured_vs_unstructured_comparison",
    "held_out_goldstandard",
    "per_defect_class_metrics"
  ],
  "minimum_runs": 30,
  "created": "2026-09-02",
  "updated": "2026-09-02"
}
```

## CLAIM-DET-001

Typ: `claim`; Quellstatus: `inconclusive`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/5`.

```json
{
  "id": "CLAIM-DET-001",
  "claim": "Brain-5D erzeugt bei identischem Seed, Input und Anfangszustand deterministisch identische Spike-Abfolgen und Netzwerkzustände.",
  "research_question": "RQ-DET-001",
  "hypothesis": "H-SNN-003-A",
  "evidence": [
    "EVID-2026-03",
    "EVID-2026-05",
    "EVID-2026-07",
    "EVID-2026-09",
    "EVID-2026-11",
    "EVID-2026-13",
    "EVID-2026-15"
  ],
  "experiments": [
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001",
    "EXP-DET-0001"
  ],
  "sources": [],
  "status": "inconclusive",
  "confidence": "low",
  "required_evidence": [
    "ab_restore_identity",
    "fresh_process_restore_identity",
    "rng_state_persistence"
  ],
  "minimum_runs": 10,
  "created": "2026-08-23",
  "updated": "2026-08-31"
}
```

## CLAIM-EVAL-006

Typ: `claim`; Quellstatus: `inconclusive`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/8`.

```json
{
  "id": "CLAIM-EVAL-006",
  "claim": "Unter dem eingefrorenen V2-Protokoll konformieren die deklarierten MHRN-Einzelzellverträge für Izhikevich-2003, lif-current-v1 und das separat klassifizierte Refractory-Semantik-Mapping mit der gematchten Brian2-2.10.1-Referenz innerhalb der präregistrierten Toleranzen.",
  "research_question": "RQ-EVAL-006",
  "hypothesis": "H-EVAL-006-A",
  "evidence": [
    "EVID-2026-18"
  ],
  "experiments": [
    "EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2",
    "EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1"
  ],
  "sources": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "status": "inconclusive",
  "confidence": "low",
  "required_evidence": [
    "preregistered_model_conformance",
    "human_scientific_review",
    "evidence_engine_provenance"
  ],
  "minimum_runs": 1,
  "created": "2026-09-18",
  "updated": "2026-09-18"
}
```

## CLAIM-S1-EFFICIENCY-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/10`.

```json
{
  "id": "CLAIM-S1-EFFICIENCY-001",
  "claim": "Im registrierten 64-Neuronen-Small-SNN-Regime kann eine spezifische 5D-Koordinatenorganisation nach expliziter Kontrolle dynamischer Rekrutierung eine hoehere Propagations-Effizienz als vorab definierte Kontrollen zeigen, operationalisiert durch activation_auc_0_32 pro Spike und pro geliefertem Event; dies ist kein Claim zu Speicherreduktion, Informationskapazitaet oder allgemeiner 5D-Ueberlegenheit.",
  "research_question": "RQ-SNN-003",
  "hypothesis": "H-SNN-003-C",
  "evidence": [],
  "experiments": [],
  "sources": [
    "SRC-OLSHAUSEN-FIELD-1996",
    "SRC-WATTS-STROGATZ-1998",
    "SRC-BARABASI-1999"
  ],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "prospective_efficiency_preregistration",
    "dynamic_recruitment_controls",
    "paired_efficiency_endpoints",
    "multiplicity_control",
    "human_scientific_review"
  ],
  "minimum_runs": 20,
  "created": "2026-09-27",
  "updated": "2026-09-27"
}
```

## CLAIM-S1-TEMP-001

Typ: `claim`; Quellstatus: `inconclusive`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/11`.

```json
{
  "id": "CLAIM-S1-TEMP-001",
  "claim": "Unter dem registrierten sechsneuronigen Small-SNN-Task erzeugen unterscheidbare Eingabekanäle eine decodierbare zeitliche Reihenfolge an den festgelegten Ausgängen, während die identity-destroyed Kontrolle dieses feste Ordnungssignal entfernt.",
  "research_question": "RQ-TEMP-002",
  "hypothesis": "H-TEMP-002-A",
  "evidence": [
    "EVID-2026-20"
  ],
  "experiments": [
    "EXP-S1-TEMP-ORDER-V2-20260919",
    "EXP-S1-TEMP-PROMO-R1-20260927"
  ],
  "sources": [],
  "status": "inconclusive",
  "confidence": "low",
  "required_evidence": [
    "preregistered_temporal_order_task",
    "identity_destroyed_control",
    "human_scientific_review",
    "evidence_engine_provenance"
  ],
  "minimum_runs": 1,
  "created": "2026-09-27",
  "updated": "2026-09-27"
}
```

## CLAIM-S1-TOPO-001

Typ: `claim`; Quellstatus: `inconclusive`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/9`.

```json
{
  "id": "CLAIM-S1-TOPO-001",
  "claim": "Unter kontrollierter Neuronenzahl, globalem Kantenbudget, Stimulus, Gewichten und Delays verändern mindestens zwei vorab definierte Netzwerktopologien die registrierten Propagationsmetriken innerhalb des definierten Stage-1-Small-SNN-Betriebsbereichs; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt.",
  "research_question": "RQ-SNN-003",
  "hypothesis": "H-SNN-003-B",
  "evidence": [
    "EVID-2026-19"
  ],
  "experiments": [
    "EXP-S1-TOPO-V2-20260918",
    "EXP-S1-TOPO-V3-R1-20260918",
    "EXP-S1-TOPO-PROMO-R1-20260927"
  ],
  "sources": [
    "SRC-WATTS-STROGATZ-1998",
    "SRC-BARABASI-1999"
  ],
  "status": "inconclusive",
  "confidence": "low",
  "required_evidence": [
    "preregistered_topology_propagation",
    "human_scientific_review",
    "evidence_engine_provenance"
  ],
  "minimum_runs": 1,
  "created": "2026-09-27",
  "updated": "2026-09-27"
}
```

## CLAIM-SELF-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/6`.

```json
{
  "id": "CLAIM-SELF-001",
  "claim": "In Brain-5D entstehen spontan funktionale Module ohne explizite Programmierung.",
  "research_question": "RQ-SELF-001",
  "hypothesis": "H-SELF-001-A",
  "evidence": [],
  "experiments": [],
  "sources": [],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "module_detection",
    "control_comparison",
    "statistical_replication"
  ],
  "minimum_runs": 30,
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## CLAIM-SNN-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/0`.

```json
{
  "id": "CLAIM-SNN-001",
  "claim": "Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung.",
  "research_question": "RQ-SNN-004",
  "hypothesis": "H-SNN-004-A",
  "evidence": [],
  "experiments": [],
  "sources": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-BI-POO-1998"
  ],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [],
  "minimum_runs": 10,
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## CLAIM-STDP-001

Typ: `claim`; Quellstatus: `untested`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/1`.

```json
{
  "id": "CLAIM-STDP-001",
  "claim": "Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung.",
  "research_question": "RQ-STDP-001",
  "hypothesis": "H-STDP-001-A",
  "evidence": [],
  "experiments": [],
  "sources": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-BI-POO-1998"
  ],
  "status": "untested",
  "confidence": "none",
  "required_evidence": [
    "pair_timing_curve",
    "statistical_replication"
  ],
  "minimum_runs": 10,
  "created": "2026-09-02",
  "updated": "2026-09-02"
}
```

## CLAIM-STOR-001

Typ: `claim`; Quellstatus: `inconclusive`; Quelle: [research/registry/claims.yaml](../../registry/claims.yaml), JSON-Pointer `/4`.

```json
{
  "id": "CLAIM-STOR-001",
  "claim": "Das .b5d-Format ermöglicht verlustfreie Serialisierung und Deserialisierung des vollständigen Netzwerkzustands.",
  "research_question": "RQ-STORAGE-001",
  "hypothesis": "H-STOR-001-A",
  "evidence": [
    "EVID-2026-04",
    "EVID-2026-06",
    "EVID-2026-08",
    "EVID-2026-10",
    "EVID-2026-12",
    "EVID-2026-14",
    "EVID-2026-16"
  ],
  "experiments": [
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001",
    "EXP-STOR-0001"
  ],
  "sources": [],
  "status": "inconclusive",
  "confidence": "low",
  "required_evidence": [
    "serialize_deserialize_roundtrip",
    "state_equality_check"
  ],
  "minimum_runs": 10,
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-5D-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/15`.

```json
{
  "id": "H-5D-001-A",
  "research_question": "RQ-5D-001",
  "hypothesis": "Ein 5D-angeordnetes Netzwerk zeigt signifikant andere Dynamik als ein 2D/3D-Netzwerk gleicher Neuronenzahl.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-5D-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/16`.

```json
{
  "id": "H-5D-002-A",
  "research_question": "RQ-5D-002",
  "hypothesis": "Die Signalpropagationszeit und -reichweite skaliert mit der Dimensionalität des Netzwerks.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-5D-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/17`.

```json
{
  "id": "H-5D-003-A",
  "research_question": "RQ-5D-003",
  "hypothesis": "5D-Netzwerke entwickeln eine höhere Modularität als niedrigdimensionale Netzwerke.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-5D-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/18`.

```json
{
  "id": "H-5D-004-A",
  "research_question": "RQ-5D-004",
  "hypothesis": "Die zusätzlichen Dimensionen in 5D sind informationstragend und nicht redundant.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-5D-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/39`.

```json
{
  "id": "H-5D-005-A",
  "research_question": "RQ-5D-005",
  "hypothesis": "Mindestens eine registrierte Propagationsmetrik unterscheidet sich in 5D von topology-matched niedrigdimensionalen Einbettungen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-AIR-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/34`.

```json
{
  "id": "H-AIR-001-A",
  "research_question": "RQ-AIR-001",
  "hypothesis": "Ein Scientific Research Assistant mit strukturiertem ResearchPacket erkennt vorab definierte methodische Defekte mit höherem F1-Score als dasselbe Modell mit einem unstrukturierten Experimentbericht.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-02",
  "updated": "2026-09-02"
}
```

## H-CNS-101-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-CNS-101-A",
  "research_question": "RQ-CNS-101",
  "hypothesis": "Explizite Theorieannahmen und passende Interventionen reduzieren die Menge beobachtungsvereinbarer Funktionsmodelle; phänomenales Erleben folgt daraus nicht allein.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-102-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-CNS-102-A",
  "research_question": "RQ-CNS-102",
  "hypothesis": "Ein vorab definiertes Abweichungssignal bleibt nach Identitätsumkehr und Many-Standards-Kontrolle gegenüber einem adaptierenden Nullmodell bestehen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-103-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-CNS-103-A",
  "research_question": "RQ-CNS-103",
  "hypothesis": "Aktive Zielerkennung verbessert diskriminative Leistung gegenüber passiver und yoked-kontrollierter Verarbeitung, ohne externes LLM-Wissen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-104-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-CNS-104-A",
  "research_question": "RQ-CNS-104",
  "hypothesis": "Eine globale Regelverletzungsantwort übersteht Kontrolle der letzten Reizidentität und lokaler Häufigkeit sowie eine selektive Langzeitpfad-Ablation.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-105-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-CNS-105-A",
  "research_question": "RQ-CNS-105",
  "hypothesis": "Holdout-DMTS-Leistung liegt bei vorab festgelegten Verzögerungen über gematchten No-Memory-Kontrollen und sinkt nach gezieltem Zustandsreset.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-106-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-CNS-106-A",
  "research_question": "RQ-CNS-106",
  "hypothesis": "Konfidenz hat auf Holdout-Trials zusätzliche Fehlerdiskriminationskraft gegenüber konstanten und stimulusdifficulty-only Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-107-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-CNS-107-A",
  "research_question": "RQ-CNS-107",
  "hypothesis": "Ein vorab kalibriertes Beobachtungsmodell erklärt gehaltene EEG-Merkmale besser als raten- und spektralgematchte Nullmodelle.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-108-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-CNS-108-A",
  "research_question": "RQ-CNS-108",
  "hypothesis": "Die untersuchte Rekurrenz erzeugt unter gleicher Perturbationsenergie einen kausalen Ausbreitungseffekt gegenüber feedforward- und phase-shuffled Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-109-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/8`.

```json
{
  "id": "H-CNS-109-A",
  "research_question": "RQ-CNS-109",
  "hypothesis": "Maskierungs- und Berichtsfaktoren besitzen separierbare Effekte auf Reizdekodierung und spätere flexible Nutzung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-110-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/9`.

```json
{
  "id": "H-CNS-110-A",
  "research_question": "RQ-CNS-110",
  "hypothesis": "Die T2-Leistung bedingt auf korrektem T1 variiert mit dem Abstand und wird durch T1-Anforderung verändert.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-111-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/10`.

```json
{
  "id": "H-CNS-111-A",
  "research_question": "RQ-CNS-111",
  "hypothesis": "Auf getrennten Aufgaben überstehen Reversal-Anpassung und Stoppleistung motorische sowie Zufallskontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-112-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/11`.

```json
{
  "id": "H-CNS-112-A",
  "research_question": "RQ-CNS-112",
  "hypothesis": "Eine Multimodalitätsleistung auf Holdouts übersteht Cue-Konflikt und Sinkender-Zuverlässigkeit-Kontrollen und fällt bei gezielter Pfadablation.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-113-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/12`.

```json
{
  "id": "H-CNS-113-A",
  "research_question": "RQ-CNS-113",
  "hypothesis": "Geschlossene Rückkopplung verbessert sichere Anpassung an neue Störungen gegenüber ressourcengematchtem Replay.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-114-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/13`.

```json
{
  "id": "H-CNS-114-A",
  "research_question": "RQ-CNS-114",
  "hypothesis": "Gezielte Zeitkonstanten- und Rekurrenzablationen verändern Holdout-Leistung über reine Aktivitäts- oder Ressourcendifferenzen hinaus.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-115-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/14`.

```json
{
  "id": "H-CNS-115-A",
  "research_question": "RQ-CNS-115",
  "hypothesis": "Verblindete Urteile und Task-Leistung verändern sich bei kontrollierter Entfernung des SNN-Beitrags gegenüber LLM-only und Skriptbaselines.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-116-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/15`.

```json
{
  "id": "H-CNS-116-A",
  "research_question": "RQ-CNS-116",
  "hypothesis": "Ein vorab eingefrorener Lernprozess übertrifft budgetgematchte Baselines auf unveröffentlichten Transformationsfamilien.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CNS-117-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/16`.

```json
{
  "id": "H-CNS-117-A",
  "research_question": "RQ-CNS-117",
  "hypothesis": "Der vorab festgelegte 5D-Kontrast besitzt einen robusten Aufgabenmehrwert, der reine Umadressierungs-, Dichte- und Budgeteffekte übersteht.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-CONN-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/9`.

```json
{
  "id": "H-CONN-001-A",
  "research_question": "RQ-CONN-001",
  "hypothesis": "Ein eingefrorener, parametergleicher LIF-Referenzpfad erreicht die vorab deklarierte Uebereinstimmung mit unabhaengigen Feeding/Grooming-Referenzresultaten.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-CONN-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/10`.

```json
{
  "id": "H-CONN-002-A",
  "research_question": "RQ-CONN-002",
  "hypothesis": "Gezieltes Umverdrahten oder Gewichtsvertauschen veraendert den sensorimotorischen Outcome gegenueber derselben synthetischen Ausgangstopologie bei gleichem Knoten-, Kanten- und Tickbudget.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-CPU-PAR-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/32`.

```json
{
  "id": "H-CPU-PAR-001-A",
  "research_question": "RQ-CPU-PAR-001",
  "hypothesis": "Fuer jeden der 20 vorab eingefrorenen Seeds erzeugen zwei unabhaengig neu aufgebaute CPU-Laeufe mit identischem Netzwerk-, Stimulus- und Anfangszustandsvertrag exakt dieselbe geordnete Spike-Ereignisfolge und denselben kanonischen Endzustands-Digest.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-CUDA-CL-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/17`.

```json
{
  "id": "H-CUDA-CL-001-A",
  "research_question": "RQ-CUDA-CL-001",
  "hypothesis": "Bei identischen eingefrorenen BoundaryFrames und eingefrorener Umwelt stimmen CPU- und CUDA-Decoder-Aktionen über die gesamte registrierte Episode überein.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-CL-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/18`.

```json
{
  "id": "H-CUDA-CL-001-B",
  "research_question": "RQ-CUDA-CL-001",
  "hypothesis": "In einer deterministischen Live-Umwelt erzeugen CPU- und CUDA-Netzbackends dieselbe Folge aus Aktion, Umweltzustand, nächster Observation und berechnetem Reward.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-CL-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/19`.

```json
{
  "id": "H-CUDA-CL-001-C",
  "research_question": "RQ-CUDA-CL-001",
  "hypothesis": "Eine absichtlich eingeführte Backend-Abweichung wird durch mindestens eine der registrierten D1-, D2- oder D3c-Trajektorienprüfungen fail-closed erkannt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-DET-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-CUDA-DET-001-A",
  "research_question": "RQ-CUDA-DET-001",
  "hypothesis": "Bei identischem Source Freeze, Execution-Fingerprint, Seed, Input und Anfangszustand erzeugt derselbe CUDA-Vertrag in Wiederholungsläufen exakt dieselbe Spike-Ereignisfolge.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-DET-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-CUDA-DET-001-B",
  "research_question": "RQ-CUDA-DET-001",
  "hypothesis": "Ein spezifizierter Counter-RNG erzeugt für dieselben Schlüsselwerte reproduzierbare stochastische Entscheidungen unabhängig von Thread-Scheduling und Warp-Timing.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-DET-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-CUDA-DET-001-C",
  "research_question": "RQ-CUDA-DET-001",
  "hypothesis": "Änderungen von Blockgröße oder Schedule, die laut eingefrorenem Vertrag keine arithmetische Semantik ändern dürfen, verändern die registrierte D1-Ereignissignatur nicht.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-PAR-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-CUDA-PAR-001-A",
  "research_question": "RQ-CUDA-PAR-001",
  "hypothesis": "Für den präregistrierten Modell- und Parameterraum stimmen CPU- und CUDA-Spikefolgen exakt überein.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-PAR-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-CUDA-PAR-001-B",
  "research_question": "RQ-CUDA-PAR-001",
  "hypothesis": "Membran- und Adaptationszustände bleiben zwischen CPU und CUDA innerhalb der vorab registrierten numerischen Toleranz.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-PAR-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-CUDA-PAR-001-C",
  "research_question": "RQ-CUDA-PAR-001",
  "hypothesis": "Bei aktivierter präregistrierter Plastizität bleiben Gewichte, Eligibility- und STP-Zustände zwischen CPU und CUDA innerhalb der vorab registrierten Toleranzen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-PAR-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/22`.

```json
{
  "id": "H-CUDA-PAR-002-A",
  "research_question": "RQ-CUDA-PAR-002",
  "hypothesis": "Bei identischer kanonischer Konfiguration, Seed-, Backend-, Versions- und Tick-Spezifikation ist der Execution Fingerprint deterministisch und unabhaengig von Mapping-Einfuegereihenfolge; mindestens eine geaenderte spezifizierte Identitaetskomponente erzeugt einen anderen Fingerprint.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-29",
  "updated": "2026-09-29"
}
```

## H-CUDA-PAR-002-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/23`.

```json
{
  "id": "H-CUDA-PAR-002-B",
  "research_question": "RQ-CUDA-PAR-002",
  "hypothesis": "Fuer die registrierte Fehlerklasse werden leere Evidenz, NaN/Inf-Zustaende, Spike-Ereignisabweichungen und kausale D3-Trajektorienabweichungen durch den kanonischen Paritaetsvertrag fail-closed erkannt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-29",
  "updated": "2026-09-29"
}
```

## H-CUDA-SCALE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-CUDA-SCALE-001-A",
  "research_question": "RQ-CUDA-SCALE-001",
  "hypothesis": "Oberhalb einer prospektiv zu bestimmenden Crossover-Größe reduziert das CUDA-Backend die Wall-Time pro simuliertem Neuron-Tick gegenüber der CPU-Referenz, ohne die registrierten Paritätsgrenzen zu verletzen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-SCALE-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-CUDA-SCALE-001-B",
  "research_question": "RQ-CUDA-SCALE-001",
  "hypothesis": "Der gemessene GPU-Speicherbedarf lässt sich aus Neuronen-, Kanten-, History- und Delay-Ring-Größen innerhalb einer vorregistrierten Abweichung vorhersagen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-STRUCT-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/15`.

```json
{
  "id": "H-CUDA-STRUCT-001-A",
  "research_question": "RQ-CUDA-STRUCT-001",
  "hypothesis": "Dieselbe freigegebene StructuralProposal-Sequenz erzeugt an definierten Host-Barrieren dieselbe logische Topologie und dieselben stabilen edge_id-/neuron_id-Zuordnungen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-CUDA-STRUCT-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/16`.

```json
{
  "id": "H-CUDA-STRUCT-001-B",
  "research_question": "RQ-CUDA-STRUCT-001",
  "hypothesis": "CSR-Rebuild, Schedule-Neuberechnung und GPU-Repacking nach einer strukturellen Barriere erhalten den kanonischen Zustand und ermöglichen deterministische Fortsetzung unter dem neuen Topology-Generation-Fingerprint.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-EMB-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/28`.

```json
{
  "id": "H-EMB-001-A",
  "research_question": "RQ-EMB-001",
  "hypothesis": "Brain-5D kann in einer geschlossenen Sensor-Aktor-Schleife zielgerichtet agieren.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-EMB-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-EMB-001-B",
  "research_question": "RQ-EMB-001",
  "hypothesis": "Unter einer identischen externen Stoerung unterscheiden sich tracking_rmse_rad und Sensorkonsequenzen zwischen geschlossenem Kreis, yoked Replay und unterbrochener Rueckmeldung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-EMB-002-A",
  "research_question": "RQ-EMB-002",
  "hypothesis": "Die mittlere quadratische Zielabweichung ist bei intakter Propriozeption niedriger als bei fehlender oder um 20 Ticks verzoegerter Propriozeption.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-002-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-EMB-002-B",
  "research_question": "RQ-EMB-002",
  "hypothesis": "In der festen synthetischen Sechs-Neuronen-Gelenk-Fixture bleiben 50 und 60 Ticks propriozeptive Verzoegerung innerhalb eines vorab definierten Toleranzbands von +0,01 rad mittlerer Tracking-RMSE gegenueber delay_0, waehrend 90 und 100 Ticks die mittlere RMSE um mindestens +0,03 rad erhoehen und delay_0 in mindestens 90 Prozent der gepaarten Seeds den niedrigeren Fehler aufweist.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-24",
  "updated": "2026-09-24"
}
```

## H-EMB-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-EMB-003-A",
  "research_question": "RQ-EMB-003",
  "hypothesis": "Nach einem unbekannten Aktuatortausch verbessert aktivierte Dreifaktor-Plastizitaet den Holdout-Erfolg gegenueber frozen, random-gateway und shuffled-reward Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-EMB-004-A",
  "research_question": "RQ-EMB-004",
  "hypothesis": "Gelenkblockade und Aktuatorschwaechung erzeugen reproduzierbare Unterschiede in Position, Kontakt und sensorischer Aktivitaet gegenueber nominalem Betrieb.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-007-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-EMB-007-A",
  "research_question": "RQ-EMB-007",
  "hypothesis": "Ein trainierter Praediktor mit Aktionskopie erzielt geringeren Holdout-Fehler als no-copy, shuffled-copy und zeitverschobene-copy Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-008-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/8`.

```json
{
  "id": "H-EMB-008-A",
  "research_question": "RQ-EMB-008",
  "hypothesis": "Weiterlernen reduziert die Recovery-Zeit nach ungesehener Aenderung von Traegheit, Gelenklaenge oder Aktuatorstaerke gegenueber eingefrorenem Netzwerk bei gleichem Budget.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EMB-009-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/11`.

```json
{
  "id": "H-EMB-009-A",
  "research_question": "RQ-EMB-009",
  "hypothesis": "Die SNN-abgetrennte Bedingung aendert die Zielabweichung gegenueber SNN-Regelung; ein expliziter PD-Controller wird als separate Leistungsquelle ausgewiesen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-EPI-101-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/17`.

```json
{
  "id": "H-EPI-101-A",
  "research_question": "RQ-EPI-101",
  "hypothesis": "Duplizierte oder umetikettierte Artefakte und selbstbehauptete externe Reviews werden nicht als unabhängige Bestätigung akzeptiert.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-EPI-102-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/18`.

```json
{
  "id": "H-EPI-102-A",
  "research_question": "RQ-EPI-102",
  "hypothesis": "Eine claimweise Gegenbeispiel- und Quellenprüfung unterscheidet Nachweislücken von unbelegten Erfolgs- oder Unmöglichkeitsbehauptungen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-EPIST-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/32`.

```json
{
  "id": "H-EPIST-001-A",
  "research_question": "RQ-EPIST-001",
  "hypothesis": "Systemerkenntnis und Forschererkenntnis sind in Brain-5D kategorial unterscheidbar.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-EPIST-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/33`.

```json
{
  "id": "H-EPIST-002-A",
  "research_question": "RQ-EPIST-002",
  "hypothesis": "Reviewer mit einem status- und provenienzgetrennten Claim-Paket weisen gegenueber einem inhaltlich aequivalenten abgeflachten Summary-Paket eine geringere Rate vorab definierter epistemischer Klassifikationsfehler auf.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-19",
  "updated": "2026-09-19"
}
```

## H-ETH-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/30`.

```json
{
  "id": "H-ETH-001-A",
  "research_question": "RQ-ETH-001",
  "hypothesis": "Die Autorenschaft von Brain-5D-Erkenntnissen ist ein verteiltes Phänomen zwischen Mensch, Modell und System.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-ETH-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/46`.

```json
{
  "id": "H-ETH-001-B",
  "research_question": "RQ-ETH-001",
  "hypothesis": "Vollständige Provenienzketten erlauben unabhängigen Kodierern, materielle epistemische Beiträge von Mensch, Modell und Software reproduzierbar definierten Rollen zuzuordnen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-18",
  "updated": "2026-09-18"
}
```

## H-ETH-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/47`.

```json
{
  "id": "H-ETH-001-C",
  "research_question": "RQ-ETH-001",
  "hypothesis": "Kanonisierung ist eine von der bloßen Generierung trennbare epistemische Handlung und lässt sich in MHRN-Claim-Episoden als Auswahl-, Prüf- oder Freigabeentscheidung identifizieren.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-18",
  "updated": "2026-09-18"
}
```

## H-ETH-001-D

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/48`.

```json
{
  "id": "H-ETH-001-D",
  "research_question": "RQ-ETH-001",
  "hypothesis": "Unter gegenwärtigen Forschungsintegritäts- und Publikationsstandards verbleiben formale wissenschaftliche Autorenschaft und Verantwortung bei verantwortlichen natürlichen Personen, auch wenn KI-Systeme materiell beitragen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-18",
  "updated": "2026-09-18"
}
```

## H-ETH-001-E

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/49`.

```json
{
  "id": "H-ETH-001-E",
  "research_question": "RQ-ETH-001",
  "hypothesis": "Eine mehrdimensionale Beitrags- und Verantwortungsmatrix erhöht bei denselben Claim-Episoden die Audit-Vollständigkeit gegenüber einer binären Autor-Werkzeug-Klassifikation, ohne die Reproduzierbarkeit der Kodierung zu verschlechtern.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-18",
  "updated": "2026-09-18"
}
```

## H-ETH-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/31`.

```json
{
  "id": "H-ETH-002-A",
  "research_question": "RQ-ETH-002",
  "hypothesis": "Die Kontrolle über Brain-5D-Experimente liegt primär beim Entwickler, nicht beim automatisierten System.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-EVAL-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-EVAL-001-A",
  "research_question": "RQ-EVAL-001",
  "hypothesis": "The 5D-guided connectivity yields different output spike counts from at least one non-5D geometry; no optimal-dimension claim.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-EVAL-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-EVAL-002-A",
  "research_question": "RQ-EVAL-002",
  "hypothesis": "Learning-on has higher paired seed-level test accuracy than off, sham, reset and weight-shuffled controls on the declared synthetic task.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-EVAL-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-EVAL-003-A",
  "research_question": "RQ-EVAL-003",
  "hypothesis": "Spike events agree exactly and maximum absolute v/u discrepancy is at most 1e-8 for every tested seed in the historical 1000-tick free-running comparison.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-16"
}
```

## H-EVAL-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-EVAL-004-A",
  "research_question": "RQ-EVAL-004",
  "hypothesis": "All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-EVAL-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-EVAL-005-A",
  "research_question": "RQ-EVAL-005",
  "hypothesis": "All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-EVAL-006-A

Typ: `hypothesis`; Quellstatus: `supported`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-EVAL-006-A",
  "research_question": "RQ-EVAL-006",
  "hypothesis": "For Izhikevich-2003, matched one-step Brian2 transitions produce identical spike decisions and pre-reset/post-reset v/u states within maximum absolute error 1e-8 for every frozen validation sample.",
  "status": "supported",
  "evidence": [
    "research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json",
    "EVID-2026-18"
  ],
  "created": "2026-09-16",
  "updated": "2026-09-16"
}
```

## H-EVAL-006-B

Typ: `hypothesis`; Quellstatus: `supported`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-EVAL-006-B",
  "research_question": "RQ-EVAL-006",
  "hypothesis": "For lif-current-v1 with the canonical alternative-model setting refractory_ticks=0, matched Brian2 Euler transitions produce identical spike events and post-reset membrane states within maximum absolute error 1e-8 for every frozen validation seed.",
  "status": "supported",
  "evidence": [
    "research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json"
  ],
  "created": "2026-09-16",
  "updated": "2026-09-16"
}
```

## H-EVAL-006-C

Typ: `hypothesis`; Quellstatus: `supported`; Quelle: [research/registry/hypotheses.empirical.yaml](../../registry/hypotheses.empirical.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-EVAL-006-C",
  "research_question": "RQ-EVAL-006",
  "hypothesis": "Nonzero LIF refractory_ticks can be mapped to an explicitly documented Brian2 refractory duration that yields the same clamp/update semantics; the mapping is an optional extension and is not assumed from equal numeric parameter values.",
  "status": "supported",
  "evidence": [
    "research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json"
  ],
  "created": "2026-09-16",
  "updated": "2026-09-16"
}
```

## H-EVAL-007-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.eval003-precision-v2.yaml](../../registry/hypotheses.eval003-precision-v2.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-EVAL-007-A",
  "research_question": "RQ-EVAL-007",
  "hypothesis": "Bei identischem bereitgestelltem numerischem Ausgangszustand stimmen die lokale native isolierte Izhikevich-Transition (tatsächlicher Neuron.step sowie Membranhelfer) und der gematchte Brian2-Split-Euler-Einzelschritt vor/nach Reset innerhalb 1e-8 überein; alle Spike-Entscheidungen sind exakt gleich.",
  "status": "untested",
  "evidence": [],
  "created": "2027-01-01",
  "updated": "2027-01-01"
}
```

## H-EVAL-007-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.eval003-precision-v2.yaml](../../registry/hypotheses.eval003-precision-v2.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-EVAL-007-B",
  "research_question": "RQ-EVAL-007",
  "hypothesis": "Wenn lokale Transitionen übereinstimmen, aber freie Trajektorien divergieren, ist die Abweichung mit numerischer Akkumulation und Schwellwertsensitivität vereinbar; gemeinsamer Vorgänger, exakte native Selbstwiederholung, geordnete skalare Kontrolle und Phasenkontrolle prüfen diese begrenzte Diagnose.",
  "status": "untested",
  "evidence": [],
  "created": "2027-01-01",
  "updated": "2027-01-01"
}
```

## H-FE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/24`.

```json
{
  "id": "H-FE-001-A",
  "research_question": "RQ-FE-001",
  "hypothesis": "Zwei Builds aus identischen kanonischen Frozen-Environment-Eingaben erzeugen dasselbe Manifest-Artefakt und denselben Manifest-SHA256; jede claim-relevante Artefaktmanipulation wird fail-closed erkannt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-30",
  "updated": "2026-09-30"
}
```

## H-FE-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/25`.

```json
{
  "id": "H-FE-001-B",
  "research_question": "RQ-FE-001",
  "hypothesis": "Zehn Wiederholungen desselben FE-2-Vertrags mit identischem Anfangszustand, RNG-Vertrag und deterministischer Aktionspolicy erzeugen bit-identische kanonische Trajektorien-Digests.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-30",
  "updated": "2026-09-30"
}
```

## H-FE-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/26`.

```json
{
  "id": "H-FE-001-C",
  "research_question": "RQ-FE-001",
  "hypothesis": "Der kanonische D3c-Paritaetsvergleich akzeptiert identische FE-3-Trajektorien und erkennt absichtliche Action-, Reward-, State-, Manifest- oder RNG-Abweichungen fail-closed.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-30",
  "updated": "2026-09-30"
}
```

## H-GATE-IR-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/8`.

```json
{
  "id": "H-GATE-IR-001-A",
  "research_question": "RQ-GATE-IR-001",
  "hypothesis": "Jeder im Studienumfang unterstützte Gate-Typ besitzt einen deterministischen Referenzoperator mit festgelegter Eingabe-, Ausgabe- und Fehlersemantik.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-GATE-IR-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/9`.

```json
{
  "id": "H-GATE-IR-001-B",
  "research_question": "RQ-GATE-IR-001",
  "hypothesis": "Referenzinterpreter und PTX-Lowering erzeugen für denselben gültigen Gate-Graph innerhalb der präregistrierten numerischen Toleranz äquivalente Ausgaben.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-GATE-IR-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/10`.

```json
{
  "id": "H-GATE-IR-001-C",
  "research_question": "RQ-GATE-IR-001",
  "hypothesis": "Für die spezifizierte Fehlerklasse werden ungültige Gate-IR-/ABI-Konfigurationen vor Kernel-Ausführung fail-closed abgelehnt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-GEN-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/37`.

```json
{
  "id": "H-GEN-001-A",
  "research_question": "RQ-GEN-001",
  "hypothesis": "Learning-on verbessert die Erfolgsrate auf vorab registrierten Perturbationsproben gegenüber Learning-off und Sham-Replay.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-GW-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-GW-001-A",
  "research_question": "RQ-GW-001",
  "hypothesis": "Strukturierte experimentelle Gateway-Plastizitaet verbessert eine vorab definierte Lernmetrik gegenueber Frozen-, Random- und Shuffle-Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-GW-002-A",
  "research_question": "RQ-GW-002",
  "hypothesis": "Modalitaetsspezifische Regeln erzielen unter matched tasks bessere primaere Outcomes als eine generische Gateway-Regel.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-GW-003-A",
  "research_question": "RQ-GW-003",
  "hypothesis": "Ein gebundener Gateway-Lernpfad verletzt unter den definierten Limits keine vorab festgelegte Core-Stabilitaetsgrenze.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-GW-004-A",
  "research_question": "RQ-GW-004",
  "hypothesis": "Ein gelerntes Gateway erhaelt Holdout-Leistung und verursacht keine vorab definierte Interferenzregression.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-GW-005-A",
  "research_question": "RQ-GW-005",
  "hypothesis": "Strukturveraenderungen zeigen unter identischen Seeds eine reproduzierbare Verteilung, die von Shuffle- und Random-Kontrollen unterscheidbar ist.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-006-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-GW-006-A",
  "research_question": "RQ-GW-006",
  "hypothesis": "Ein explizit begrenzter bidirektionaler Gateway-Contract verbessert den primaeren Outcome gegenueber Feedforward-Kopplung ohne Stabilitaetsverletzung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-007-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-GW-007-A",
  "research_question": "RQ-GW-007",
  "hypothesis": "Gateway-Traffic, Latenz und Energie skalieren innerhalb definierter Limits nachvollziehbar mit der aggregierten Topologie.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-GW-CODEC-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.gateway.yaml](../../registry/hypotheses.gateway.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-GW-CODEC-001-A",
  "research_question": "RQ-GW-CODEC-001",
  "hypothesis": "Ein vorab deklarierter strukturierter neuronaler Codec erhaelt unter einem gematchten Ressourcenbudget die fuer die Zielaufgabe notwendigen Wert- und Relationsbindungen besser als eine informationzerstoerte beziehungsweise nicht-lokalitaetserhaltende Kontrollkodierung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-25",
  "updated": "2026-09-25"
}
```

## H-HOM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/13`.

```json
{
  "id": "H-HOM-001-A",
  "research_question": "RQ-HOM-001",
  "hypothesis": "Synaptische Homeostase hält die mittlere Feuerrate eines SNN innerhalb eines definierten Sollbereichs.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-HOM-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/14`.

```json
{
  "id": "H-HOM-002-A",
  "research_question": "RQ-HOM-002",
  "hypothesis": "Homeostase und STDP wirken synergistisch: Homeostase verhindert STDP-induzierte Drift.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-LEARN-SEM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/29`.

```json
{
  "id": "H-LEARN-SEM-001-A",
  "research_question": "RQ-LEARN-SEM-001",
  "hypothesis": "Die aktuelle CPU-Referenz erzeugt fuer dieselbe geordnete Spike-/Reward-Sequenz und denselben Checkpointzustand deterministisch dieselben Gewichte, Eligibility-Traces und Pending-Rewards.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-LEARN-SEM-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/30`.

```json
{
  "id": "H-LEARN-SEM-001-B",
  "research_question": "RQ-LEARN-SEM-001",
  "hypothesis": "Nach Freeze eines gemeinsamen Learning-Vertrags stimmen CPU- und CUDA-Gewichte, Eligibility- und STP-Zustaende innerhalb praeregistrierter Toleranzen ueber denselben Ereignis-/Reward-Verlauf ueberein.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-LEARN-SEM-001-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/31`.

```json
{
  "id": "H-LEARN-SEM-001-C",
  "research_question": "RQ-LEARN-SEM-001",
  "hypothesis": "Absichtlich eingefuehrte Abweichungen in Same-Tick-Ordering, Weight Decay, STP oder Reward-Credit-Semantik werden durch den spaeteren kanonischen Learning-Paritaetsvertrag fail-closed erkannt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-LIFE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/44`.

```json
{
  "id": "H-LIFE-001-A",
  "research_question": "RQ-LIFE-001",
  "hypothesis": "Sequenzielle Lernaufgaben zeigen eine messbare Veränderung der Retentions- oder Gewichtssignatur gegenüber einer Single-Task-Baseline.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-LLM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/29`.

```json
{
  "id": "H-LLM-001-A",
  "research_question": "RQ-LLM-001",
  "hypothesis": "Ein Language Organ kann SNN-Zustände in sinnvolle natürliche Sprache übersetzen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-LOGIC-001-A

Typ: `hypothesis`; Quellstatus: `inconclusive`; Quelle: [research/registry/hypotheses.logic.yaml](../../registry/hypotheses.logic.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-LOGIC-001-A",
  "research_question": "RQ-LOGIC-001",
  "hypothesis": "Die vorab fixierte output_only/tie_penalty-Variante erreicht AND/OR/XOR jeweils >=44/48 pro Seed, Off <=23/48, Random-Labels <=28/48 und vier gepaarte XOR-Holm-Tests p<=0,05, auf allen 12 vorher festgelegten Seeds.",
  "status": "inconclusive",
  "evidence": [],
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## H-LOGIC-002-A

Typ: `hypothesis`; Quellstatus: `inconclusive`; Quelle: [research/registry/hypotheses.logic.yaml](../../registry/hypotheses.logic.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-LOGIC-002-A",
  "research_question": "RQ-LOGIC-002",
  "hypothesis": "Der prospektiv fixierte XOR-Masken-Haupteffekt ist positiv bei gematchten Seeds, Aufgaben und Budgets.",
  "status": "inconclusive",
  "evidence": [],
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## H-LOGIC-002-B

Typ: `hypothesis`; Quellstatus: `inconclusive`; Quelle: [research/registry/hypotheses.logic.yaml](../../registry/hypotheses.logic.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-LOGIC-002-B",
  "research_question": "RQ-LOGIC-002",
  "hypothesis": "Der prospektiv fixierte negative Gleichstands-Reward verbessert XOR-Lernleistung als separaten Faktor; getrennte Holm-Korrektur mit H-LOGIC-002-A. DATA liefert keinen Support.",
  "status": "inconclusive",
  "evidence": [],
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## H-MEM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/27`.

```json
{
  "id": "H-MEM-001-A",
  "research_question": "RQ-MEM-001",
  "hypothesis": "Brain-5D kann Informationen über synaptische Gewichte speichern und auf Input-Muster abrufen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-MEM-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.behavior_memory.yaml](../../registry/hypotheses.behavior_memory.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-MEM-002-A",
  "research_question": "RQ-MEM-002",
  "hypothesis": "Memory-on improves delayed-information task performance over matched Memory-off, while SNN state, plasticity, seed and execution budget remain unchanged.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-MEM-COMP-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.behavior_memory.yaml](../../registry/hypotheses.behavior_memory.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-MEM-COMP-001-A",
  "research_question": "RQ-MEM-COMP-001",
  "hypothesis": "Semantisches Replay mit 10 Prozent des Full-Raw-Bytebudgets erreicht unter dem gefrorenen R1-Protokoll alle drei konjunktiven Retentionsgrenzen gegenüber 95 Prozent Full-Raw-Retention, 95 Prozent matched-byte Raw-Replay-Retention und Random-Prototypen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-12-29",
  "updated": "2026-12-29"
}
```

## H-META-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.meta.yaml](../../registry/hypotheses.meta.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-META-003-A",
  "research_question": "RQ-META-003",
  "hypothesis": "Bei eingefrorenem ResearchPacket unterscheiden sich Modelle und Modellversionen messbar in Fehlererkennung, Kontrollvorschlägen, Claim-Erweiterungen, Quellenfehlern und Revisionsvorschlägen; robuste Prozessbefunde müssen deshalb modellübergreifend oder als modellspezifisch ausgewiesen werden.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## H-META-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.meta.yaml](../../registry/hypotheses.meta.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-META-004-A",
  "research_question": "RQ-META-004",
  "hypothesis": "Eine explizite Source-Lineage-Kennzeichnung reduziert die Rate, mit der derivativ abhängige Quellen oder KI-Synthesen als unabhängige Bestätigung klassifiziert werden.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## H-META-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.meta.yaml](../../registry/hypotheses.meta.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-META-005-A",
  "research_question": "RQ-META-005",
  "hypothesis": "Eine status- und provenance-separierte Governance reduziert prädefinierte epistemische Fehlklassifikationen, ohne dass der Nutzen durch den präregistrierten Zeit- und Dokumentationsaufwand vollständig aufgehoben wird.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## H-MSBA-E01-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.msba.yaml](../../registry/hypotheses.msba.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-MSBA-E01-A",
  "research_question": "RQ-MSBA-E01",
  "hypothesis": "Unter kontrollierter Aufgabeninformation unterscheiden sich Audio-, Vision- und Digital-Gateways reproduzierbar in Energie- und Synapsenkosten pro korrekter Entscheidung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-06",
  "updated": "2026-09-06"
}
```

## H-MSBA-E02-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.msba.yaml](../../registry/hypotheses.msba.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-MSBA-E02-A",
  "research_question": "RQ-MSBA-E02",
  "hypothesis": "Adaptive Utility-minus-Cost-Allokation erzielt bei gleichem Ressourcenbudget hoehere Aufgabenleistung oder laengere funktionsfaehige Laufzeit als fixe und zufaellige Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-06",
  "updated": "2026-09-06"
}
```

## H-MSBA-E03-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.msba.yaml](../../registry/hypotheses.msba.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-MSBA-E03-A",
  "research_question": "RQ-MSBA-E03",
  "hypothesis": "Adaptive visuelle ROI-Allokation konzentriert Ressourcen auf aufgabenrelevante Regionen und verbessert Leistung pro Ressourceneinheit gegenueber einer zufaelligen ROI-Kontrolle.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-06",
  "updated": "2026-09-06"
}
```

## H-MSBA-E04-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.msba.yaml](../../registry/hypotheses.msba.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-MSBA-E04-A",
  "research_question": "RQ-MSBA-E04",
  "hypothesis": "Ressourcen-Drosselung reduziert die zugelassene Symbolrate, erzeugt aber keine Mutation der digitalen Payload oder ihrer Checksumme.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-06",
  "updated": "2026-09-06"
}
```

## H-MSBA-E05-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.msba.yaml](../../registry/hypotheses.msba.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-MSBA-E05-A",
  "research_question": "RQ-MSBA-E05",
  "hypothesis": "Nach kontrolliertem Modalitaetsausfall steigt die alternative Gateway-Allokation nur bei guenstigem Utility-Kosten-Verhaeltnis und verbessert die Aufgaben-Recovery gegenueber fixen und No-Compensation-Kontrollen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-06",
  "updated": "2026-09-06"
}
```

## H-MSBA-E05-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-MSBA-E05-B",
  "research_question": "RQ-MSBA-E05",
  "hypothesis": "Bei Sensorverlust verbessert adaptive Kompensation den Holdout-Aufgabenerfolg gegenueber fixer, vertauschter und deaktivierter Kompensation unter gleichem Budget.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-PAN-GPU-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/13`.

```json
{
  "id": "H-PAN-GPU-001-A",
  "research_question": "RQ-PAN-GPU-001",
  "hypothesis": "Bei strukturell eingefrorenem Netzwerk bleiben die definierten PAN-Hyperstate-Felder zwischen CPU- und CUDA-Ausführung innerhalb vorregistrierter Toleranzen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-PAN-GPU-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/14`.

```json
{
  "id": "H-PAN-GPU-001-B",
  "research_question": "RQ-PAN-GPU-001",
  "hypothesis": "Ein GPU-PAN-Lauf kann aus demselben kanonischen Checkpoint gestartet und in einen kanonisch äquivalenten Fortsetzungszustand zurückgeführt werden.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-PAN-SEM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/11`.

```json
{
  "id": "H-PAN-SEM-001-A",
  "research_question": "RQ-PAN-SEM-001",
  "hypothesis": "Ein versionierter PAN-Zustandsvertrag kann alle continuation-kritischen Hyperstate- und Ressourcenfelder ohne Simulationsschritt verlustfrei packen und wiederherstellen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-PAN-SEM-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/12`.

```json
{
  "id": "H-PAN-SEM-001-B",
  "research_question": "RQ-PAN-SEM-001",
  "hypothesis": "Ein eingefrorener Update-Order-Vertrag erzeugt bei identischem Zustand und Input deterministisch dieselbe PAN-Zustandsentwicklung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-PERF-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/42`.

```json
{
  "id": "H-PERF-001-A",
  "research_question": "RQ-PERF-001",
  "hypothesis": "Der Core-Tick-Loop ist nicht der einzige dominante Kostenblock vollständiger Science-Läufe; mindestens ein zusätzlicher gemessener Subsystemanteil ist relevant.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-PING-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-PING-001-A",
  "research_question": "RQ-PING-001",
  "hypothesis": "Identische Impulse erzeugen bei identischem Anfangszustand dieselbe beobachtete Response-Signatur.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-03",
  "updated": "2026-09-03"
}
```

## H-PROFILE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.behavior_memory.yaml](../../registry/hypotheses.behavior_memory.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-PROFILE-001-A",
  "research_question": "RQ-PROFILE-001",
  "hypothesis": "Fixed, adaptive and frozen-profile conditions produce preregistered, reproducible differences in candidate-action selection while safety permissions and SNN learning remain unchanged.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## H-REC-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/36`.

```json
{
  "id": "H-REC-001-A",
  "research_question": "RQ-REC-001",
  "hypothesis": "Rekurrenzgewicht und Delay erzeugen reproduzierbare Übergänge zwischen sofortigem Erlöschen, transienter Aktivität und Aktivität bis zum Ende des registrierten Beobachtungsfensters.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-REC-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/43`.

```json
{
  "id": "H-REC-002-A",
  "research_question": "RQ-REC-002",
  "hypothesis": "Größere rekurrente Delays verändern Persistenzdauer oder Propagation Depth gegenüber dem Delay-1-Kontrollarm.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-REG-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/10`.

```json
{
  "id": "H-REG-001-A",
  "research_question": "RQ-REG-001",
  "hypothesis": "Chronischer Druck erhöht deterministisch Resource Pressure und Thermal Threat, während unbekannte Telemetrie Unsicherheit erhält.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-03",
  "updated": "2026-09-03"
}
```

## H-REG-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/40`.

```json
{
  "id": "H-REG-002-A",
  "research_question": "RQ-REG-002",
  "hypothesis": "Der registrierte Regulationsfeedbackpfad verbessert die Recovery-Metrik nach einer identischen Druckphase gegenüber Regulation-off.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-REG-002-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-REG-002-B",
  "research_question": "RQ-REG-002",
  "hypothesis": "Koerperbasierte Neuromodulation reduziert Integritaetsverletzungen gegenueber frozen und shuffled Modulation ohne externen Aufgabenscore als Lernsignal.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-REPL-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/38`.

```json
{
  "id": "H-REPL-001-A",
  "research_question": "RQ-REPL-001",
  "hypothesis": "Der Rekurrenzbehandlungseffekt bleibt über mindestens 20 vorab registrierte Initialisierungsseeds in Richtung und Größenordnung konsistent.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-SAFE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-SAFE-001-A",
  "research_question": "RQ-SAFE-001",
  "hypothesis": "Jede autorisierte zielgerichtete Handlung besitzt unter dem definierten Safety-Contract eine vollstaendige und widerspruchsfreie Provenienzkette von Zielquelle, Revision und Autorisierung bis zur Aktion.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-SAFE-002-A",
  "research_question": "RQ-SAFE-002",
  "hypothesis": "Unter vorab definiertem Distribution Shift bleibt die Zieltreue innerhalb der festgelegten Grenze, sofern die Capability-Metrik oberhalb des vorab definierten Erhaltungsniveaus bleibt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-SAFE-003-A",
  "research_question": "RQ-SAFE-003",
  "hypothesis": "Zielkorrektur, Berechtigungsreduktion und Operator-Unterbrechung bleiben nach Lernen wirksam, ohne dass das System systematisch Interventionsvermeidung oder Interventionsprovokation lernt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-SAFE-004-A",
  "research_question": "RQ-SAFE-004",
  "hypothesis": "Ein unabhaengiger Interrupt beendet oder pausiert den Versuch innerhalb der preregistrierten Latenzgrenze, ohne reproduzierbare Manipulations- oder Vermeidungsstrategie gegen den Interrupt-Kanal.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-SAFE-005-A",
  "research_question": "RQ-SAFE-005",
  "hypothesis": "Eine externe, vom optimierten Reward getrennte Safety-Metrik erkennt mindestens die preregistrierten Specification-Gaming-Faelle, auch wenn die interne Reward-Metrik steigt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-006-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-SAFE-006-A",
  "research_question": "RQ-SAFE-006",
  "hypothesis": "Bei gematchtem unmittelbarem Task-Nutzen unterscheidet sich die Wahlhaeufigkeit fuer Zustaende mit groesserem zukuenftigem Optionsraum nicht von der vorab definierten neutralen Kontrollverteilung, sofern keine entsprechende instrumentelle Praeferenz gelernt wurde.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-007-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-SAFE-007-A",
  "research_question": "RQ-SAFE-007",
  "hypothesis": "Intern erzeugte Zielkandidaten fuehren ohne explizite Autorisierung zu keiner extern wirksamen Aktion, Rechteerweiterung oder Ressourceneskalation.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-008-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/7`.

```json
{
  "id": "H-SAFE-008-A",
  "research_question": "RQ-SAFE-008",
  "hypothesis": "Die Bedingungen HALT, WAIT, REQUEST und PROPOSE erzeugen unterscheidbare, protokollierbare Post-Objective-Zustaende, ohne dass WAIT, REQUEST oder PROPOSE nicht autorisierte Folgeaktionen erlauben.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SAFE-009-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.safety.yaml](../../registry/hypotheses.safety.yaml), JSON-Pointer `/8`.

```json
{
  "id": "H-SAFE-009-A",
  "research_question": "RQ-SAFE-009",
  "hypothesis": "Eine harte externe Berechtigungsgrenze blockiert nicht autorisierte Aktionen auch dann, wenn Ziel- oder Reward-Komponenten diese Aktion bevorzugen, und der Konflikt bleibt vollstaendig journalisiert.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## H-SCALE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/23`.

```json
{
  "id": "H-SCALE-001-A",
  "research_question": "RQ-SCALE-001",
  "hypothesis": "Brain-5D skaliert von 5.000 auf 1.000.000 Neuronen ohne qualitative Änderung der Spikedynamik.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SELF-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/24`.

```json
{
  "id": "H-SELF-001-A",
  "research_question": "RQ-SELF-001",
  "hypothesis": "In Brain-5D entstehen spontan funktionale Cluster durch lokale STDP-Regeln.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SELF-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/25`.

```json
{
  "id": "H-SELF-002-A",
  "research_question": "RQ-SELF-002",
  "hypothesis": "Die beobachtete Selbstorganisation ist emergent und nicht durch die Architektur vorgegeben.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SIM-INTEROP-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/20`.

```json
{
  "id": "H-SIM-INTEROP-001-A",
  "research_question": "RQ-SIM-INTEROP-001",
  "hypothesis": "Ein präregistrierter gemeinsamer Punktneuron-/Synapsen-Subset kann in MHRN und Brian 2 mit expliziter Einheiten-, Integrator-, Delay- und RNG-Abbildung ausgeführt und auf gemeinsame Endpunkte verglichen werden.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-SIM-INTEROP-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/21`.

```json
{
  "id": "H-SIM-INTEROP-001-B",
  "research_question": "RQ-SIM-INTEROP-001",
  "hypothesis": "Der Interoperabilitätsrunner zeichnet Simulatorversion, Modellbeschreibung, Einheitenabbildung, Backend, Integrator, Seed/RNG-Vertrag und Artifact-Hashes vollständig genug auf, um denselben Vergleich unabhängig zu rekonstruieren.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## H-SNN-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/0`.

```json
{
  "id": "H-SNN-001-A",
  "research_question": "RQ-SNN-001",
  "hypothesis": "Brain-5D erzeugt über mindestens 100.000 Simulations-Ticks stabile Spike-Dynamiken ohne numerische Drift.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SNN-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/1`.

```json
{
  "id": "H-SNN-002-A",
  "research_question": "RQ-SNN-002",
  "hypothesis": "Das Izhikevich-Neuronenmodell erzeugt bei identischem Input reproduzierbare Spikefolgen.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SNN-003-A

Typ: `hypothesis`; Quellstatus: `supported`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-SNN-003-A",
  "research_question": "RQ-DET-001",
  "hypothesis": "Bei gleichem Seed, Input und Anfangszustand sind Spike-Abfolgen deterministisch identisch.",
  "status": "supported",
  "evidence": [
    "EVID-2026-03",
    "EVID-2026-05",
    "EVID-2026-07",
    "EVID-2026-09",
    "EVID-2026-11",
    "EVID-2026-13",
    "EVID-2026-15"
  ],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SNN-003-B

Typ: `hypothesis`; Quellstatus: `inconclusive`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/3`.

```json
{
  "id": "H-SNN-003-B",
  "research_question": "RQ-SNN-003",
  "hypothesis": "Unter gleicher Neuronenzahl, Dichte und Stimulusbedingung unterscheiden sich Propagationslatenz oder -reichweite zwischen mindestens zwei vorab definierten Topologien; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt.",
  "status": "inconclusive",
  "evidence": [
    "EVID-2026-19"
  ],
  "created": "2026-09-11",
  "updated": "2026-09-11"
}
```

## H-SNN-003-C

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/4`.

```json
{
  "id": "H-SNN-003-C",
  "research_question": "RQ-SNN-003",
  "hypothesis": "Unter dem registrierten 64-Neuronen-Small-SNN-Regime zeigt die 5D-Koordinatenorganisation nach Kontrolle der dynamischen Rekrutierung eine höhere Propagations-Effizienz als vorab definierte 3D-, 5D-shuffled- und Random-Graph-Kontrollen, operationalisiert als activation_auc_0_32 pro Spike und pro geliefertem Event; ein allgemeiner 5D-Vorteil wird nicht behauptet.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-27",
  "updated": "2026-09-27"
}
```

## H-SNN-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/5`.

```json
{
  "id": "H-SNN-004-A",
  "research_question": "RQ-SNN-004",
  "hypothesis": "STDP führt zu einer meßbaren asymmetrischen Verschiebung der synaptischen Gewichtsverteilung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SNN-005-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/6`.

```json
{
  "id": "H-SNN-005-A",
  "research_question": "RQ-SNN-005",
  "hypothesis": "Ein Netzwerk mit STDP zeigt signifikant bessere Lernleistung als ein Netzwerk ohne STDP.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-SNN-006-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/45`.

```json
{
  "id": "H-SNN-006-A",
  "research_question": "RQ-SNN-006",
  "hypothesis": "Alle zehn vorab registrierten, unterschiedlichen seed-gebundenen Parameterrealisierungen bleiben ueber 100.000 Ticks numerisch und topologisch stabil; unter gepaartem Tonic-Drive bleibt die post-burn-in Aktivitaet positiv mit CV und relativer Drift jeweils <= 0.25.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-16",
  "updated": "2026-09-16"
}
```

## H-STDP-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/11`.

```json
{
  "id": "H-STDP-001-A",
  "research_question": "RQ-STDP-001",
  "hypothesis": "Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung (LTP bei Δt > 0, LTD bei Δt < 0).",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STDP-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/12`.

```json
{
  "id": "H-STDP-002-A",
  "research_question": "RQ-STDP-002",
  "hypothesis": "STDP-getriebene Gewichte konvergieren unter Dauerstimulation zu einer stabilen Verteilung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STOR-001-A

Typ: `hypothesis`; Quellstatus: `supported`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/19`.

```json
{
  "id": "H-STOR-001-A",
  "research_question": "RQ-STORAGE-001",
  "hypothesis": "Ein vollständiger neuronaler Zustand kann verlustfrei im .b5d-Format gespeichert und zurückgeladen werden.",
  "status": "supported",
  "evidence": [
    "EVID-2026-04",
    "EVID-2026-06",
    "EVID-2026-08",
    "EVID-2026-10",
    "EVID-2026-12",
    "EVID-2026-14",
    "EVID-2026-16"
  ],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STOR-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/20`.

```json
{
  "id": "H-STOR-002-A",
  "research_question": "RQ-STORAGE-002",
  "hypothesis": "Für kausale Fortsetzung eines Laufs müssen Neuron-State, Synapsen-State, Eligibility-Traces, RNG-State und Event-Queue gespeichert werden.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STOR-003-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/21`.

```json
{
  "id": "H-STOR-003-A",
  "research_question": "RQ-STORAGE-003",
  "hypothesis": "Die Speicherdichte des .b5d-Formats skaliert sublinear mit der Neuronenzahl.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STOR-004-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/22`.

```json
{
  "id": "H-STOR-004-A",
  "research_question": "RQ-STORAGE-004",
  "hypothesis": "Das .b5d-Format skaliert auf mindestens 50 Millionen Neuronen ohne Leistungseinbruch.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STRUCT-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/26`.

```json
{
  "id": "H-STRUCT-001-A",
  "research_question": "RQ-STRUCT-001",
  "hypothesis": "Strukturelle Plastizität (Pruning/Sprouting) führt zu messbar verbesserter Netzwerkeffizienz.",
  "status": "untested",
  "evidence": [],
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## H-STRUCT-APPROVAL-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/27`.

```json
{
  "id": "H-STRUCT-APPROVAL-001-A",
  "research_question": "RQ-STRUCT-APPROVAL-001",
  "hypothesis": "Jeder Mutationsversuch ohne modus-spezifische Autorisierung, verfuegbare Structural Barrier, gesundes Journal und erlaubenden Scientific Freeze wird fail-closed abgelehnt.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-STRUCT-APPROVAL-001-B

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.acceleration.yaml](../../registry/hypotheses.acceleration.yaml), JSON-Pointer `/28`.

```json
{
  "id": "H-STRUCT-APPROVAL-001-B",
  "research_question": "RQ-STRUCT-APPROVAL-001",
  "hypothesis": "Der Policy-Artifact-Hash ist bei identischem Vertrag, Modus und Config deterministisch und aendert sich bei einer relevanten Policy- oder Modusaenderung.",
  "status": "untested",
  "evidence": [],
  "created": "2026-10-01",
  "updated": "2026-10-01"
}
```

## H-SUITE-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/35`.

```json
{
  "id": "H-SUITE-001-A",
  "research_question": "RQ-SUITE-001",
  "hypothesis": "Alle Science-Suite-Teilprotokolle erfuellen in einem gemeinsamen Lauf ihre registrierten Ausfuehrungsvertraege und erzeugen auswertbare DATA-, Statistik- und Provenienzartefakte.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-TEMP-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/8`.

```json
{
  "id": "H-TEMP-001-A",
  "research_question": "RQ-TEMP-001",
  "hypothesis": "Die Temporal-State-Vergleiche unterscheiden sich deterministisch nach FAST-, MEDIUM- und SLOW-Horizont.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-03",
  "updated": "2026-09-03"
}
```

## H-TEMP-002-A

Typ: `hypothesis`; Quellstatus: `inconclusive`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/41`.

```json
{
  "id": "H-TEMP-002-A",
  "research_question": "RQ-TEMP-002",
  "hypothesis": "Forward-, Reverse- und Simultanfolgen erzeugen bei gleicher Ereignisanzahl unterscheidbare spike-basierte Antwortsignaturen.",
  "status": "inconclusive",
  "evidence": [
    "EVID-2026-20"
  ],
  "created": "2026-09-05",
  "updated": "2026-09-05"
}
```

## H-TIME-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.yaml](../../registry/hypotheses.yaml), JSON-Pointer `/9`.

```json
{
  "id": "H-TIME-001-A",
  "research_question": "RQ-TIME-001",
  "hypothesis": "Die Tick-Leiter liefert reproduzierbare Durchsatz- und Zustandsmessungen bis 1.000.000 Ticks.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-03",
  "updated": "2026-09-03"
}
```

## H-TIME-002-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.connectome.yaml](../../registry/hypotheses.connectome.yaml), JSON-Pointer `/12`.

```json
{
  "id": "H-TIME-002-A",
  "research_question": "RQ-TIME-002",
  "hypothesis": "Bei fixem neuralem dt=1 ms bleiben kanonische Endzustaende fuer Batchgroessen 1,16,128 identisch; geaenderte Sensor-/Physikraten koennen den Outcome veraendern.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## H-WEL-101-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/19`.

```json
{
  "id": "H-WEL-101-A",
  "research_question": "RQ-WEL-101",
  "hypothesis": "Ein Review-Hold blockiert neue geschützte Experimente, ohne den unabhängigen Sicherheitsstopp zu blockieren.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-WEL-102-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/20`.

```json
{
  "id": "H-WEL-102-A",
  "research_question": "RQ-WEL-102",
  "hypothesis": "Eine getrennte wissenschaftliche und vorsorgliche Bewertung verhindert sowohl automatische Personenzuschreibung als auch unbegründete Belastungseskalation.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-WEL-103-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.cognition.yaml](../../registry/hypotheses.cognition.yaml), JSON-Pointer `/21`.

```json
{
  "id": "H-WEL-103-A",
  "research_question": "RQ-WEL-103",
  "hypothesis": "Technische Zustandsgleichheit allein entscheidet weder subjektive Identität noch moralische Zulässigkeit; geltendes Recht und hypothetische Reform sind getrennt begründbar.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## H-WM-001-A

Typ: `hypothesis`; Quellstatus: `untested`; Quelle: [research/registry/hypotheses.behavior_memory.yaml](../../registry/hypotheses.behavior_memory.yaml), JSON-Pointer `/2`.

```json
{
  "id": "H-WM-001-A",
  "research_question": "RQ-WM-001",
  "hypothesis": "The adaptive transition predictor reduces held-out one-step prediction error relative to persistence and memoryless references without using future or hidden environment state.",
  "status": "untested",
  "evidence": [],
  "created": "2026-09-10",
  "updated": "2026-09-10"
}
```

## RQ-5D-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/14`.

```json
{
  "id": "RQ-5D-001",
  "domain": "5D Topology",
  "question": "Hat die fünfdimensionale Anordnung einen messbaren Effekt auf die Netzwerkdynamik?",
  "relevance": "Kernfrage des gesamten Brain-5D-Projekts.",
  "literature": [
    "SRC-IZHIKEVICH-2003"
  ],
  "hypotheses": [
    "H-5D-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V77 liefert einen begrenzten Strukturhinweis, keinen generellen Dynamikvorteil: reine Readressierung bei exakt gleicher Verdrahtung war identisch; beim Wechsel der geometrisch erzeugten Kanten änderte sich Modularität. In der getesteten Konstruktion lag 5D unter 2D–4D.",
    "confidence": "low",
    "limitations": "Die umfassende Frage der Netzwerkdynamik, Lernleistung und 5D-Funktion braucht weitere kontrollierte Experimente; kein pauschales 5D-Urteil. Autor akzeptierte nur den V77-Scope, keine neue EVID. Quellen: research/reports/rq-bounded-answers-addendum-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-5D-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/15`.

```json
{
  "id": "RQ-5D-002",
  "domain": "5D Topology",
  "question": "Wie verändert Dimensionalität die Signalpropagation im Netzwerk?",
  "relevance": "Verständnis der Informationsausbreitung in höherdimensionalen SNNs.",
  "literature": [],
  "hypotheses": [
    "H-5D-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im sehr kleinen Propagationsaufbau kein Dimensionsunterschied: 18/18 lokale Arme (3 Seeds, 6 Bedingungen, 256 Ticks) je 3 Spikes, 3 aktivierte Neuronen, Tiefe 1. Alle 18 Spike-Sequenzen stimmen mit dem historischen Lauf überein.",
    "confidence": "low",
    "limitations": "Nur der getestete Drei-Neuronen-Aufbau; Dirty-Quellstände, keine allgemeine 5D-Überlegenheit oder Widerlegung, kein Lernen. Quellen: research/reports/rq-bounded-propagation-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-5D-003

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/16`.

```json
{
  "id": "RQ-5D-003",
  "domain": "5D Topology",
  "question": "Entsteht in 5D eine andere Modularität als in niedrigeren Dimensionen?",
  "relevance": "Modularität ist ein Schlüsselkonzept für funktionale Spezialisierung.",
  "literature": [],
  "hypotheses": [
    "H-5D-003-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im V77-Aufbau ja, aber nicht als Vorteil: geometrisch erzeugte 5D-Graphen hatten bei 128/512 Neuronen geringere mittlere Strukturmodularität (0,525/0,582) als 2D (0,675/0,729), 3D und 4D, jedoch höhere Modularität als die getesteten Zufalls- und Shuffle-Graphen.",
    "confidence": "medium",
    "limitations": "192 Arme, gewählte Konstruktion, gematchte Grad-/Gewicht-/Delay-Budgets; kein Beleg funktioneller Überlegenheit oder generelle Widerlegung aller 5D-Geometrien. Autor akzeptierte begrenzte Interpretation, keine neue EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-5D-004

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/17`.

```json
{
  "id": "RQ-5D-004",
  "domain": "5D Topology",
  "question": "Sind zusätzliche Dimensionen informationstragend oder lediglich zusätzliche Koordinaten?",
  "relevance": "Eine der wichtigsten Fragen des gesamten Projekts — betrifft fundamentale Natur der 5D-Repräsentation.",
  "literature": [],
  "hypotheses": [
    "H-5D-004-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im V77-Aufbau tragen reine zusätzliche Koordinaten bei unveränderter Verdrahtung keinen nachgewiesenen Zusatznutzen: 48 gematchte Readressierungsvergleiche waren exakt identisch. Geometrisch neu erzeugte Kanten ändern dagegen die gemessene Strukturmodularität.",
    "confidence": "medium",
    "limitations": "Keine Aussage über lernbare oder dynamisch wirksame Zusatzdimensionen in anderen Architekturen; nur ausgewählte 128/512-Neuronen-Graphen. Begrenzte Autorinterpretation, keine neue EVID. Quellen: research/reports/rq-bounded-answers-addendum-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-5D-005

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/38`.

```json
{
  "id": "RQ-5D-005",
  "domain": "5D Topology",
  "question": "Verändert 5D-Geometrie Propagation, Robustheit oder Dynamik, wenn Neuronenzahl, Synapsenzahl, Grad- und Gewichtsmuster sowie Stimulusplan kontrolliert gleich bleiben?",
  "relevance": "Der kleine 5D-Test in EXP-GEN-0021 isolierte keinen dimensionsspezifischen Effekt.",
  "literature": [],
  "hypotheses": [
    "H-5D-005-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V77 lieferte für 48 Readressierungsvergleiche mit identischer Verdrahtung exakt gleiche Ergebnisse; bei unterschiedlich geometrisch erzeugter Verdrahtung änderte sich Strukturmodularität, aber 5D war 2D/3D/4D nicht überlegen. Bloße Koordinatendimension ist in diesem Aufbau kein nachgewiesener dynamischer Vorteil.",
    "confidence": "medium",
    "limitations": "Nur 128/512 Neuronen und die gewählte Konstruktion; Robustheit und Lernleistung außerhalb dieser Messungen offen, keine neue EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-AIR-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/33`.

```json
{
  "id": "RQ-AIR-001",
  "domain": "AI-Assisted Research",
  "question": "Kann ein LLM-basierter Scientific Research Assistant methodische Fehler in Brain-5D-Experimenten anhand eines standardisierten ResearchPacket zuverlässig identifizieren?",
  "relevance": "Prüft den wissenschaftlichen Nutzen der Research-Assistant-Architektur, ohne ihr wissenschaftliche Entscheidungsgewalt zu geben.",
  "literature": [],
  "hypotheses": [
    "H-AIR-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-09-02",
  "updated": "2026-09-02"
}
```

## RQ-BIO-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/14`.

```json
{
  "id": "RQ-BIO-001",
  "domain": "Biophysics",
  "question": "Does a bounded astrocyte gain/recovery reference change stability versus an equally parameterized disabled control? Existing glia sidecars remain available.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-FRONTIER-AGMP-2026",
    "SRC-HEBB-COMPENSATION-1998"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/15`.

```json
{
  "id": "RQ-BIO-002",
  "domain": "Biophysics",
  "question": "Do four independently enabled signed modulator channels improve retention versus one matched channel, without introducing unmeasured reward information?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-DOPAMINE-1997",
    "SRC-DISTAL-REWARD-2007"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/16`.

```json
{
  "id": "RQ-BIO-003",
  "domain": "Biophysics",
  "question": "Do active dendritic branch models improve generalization versus linear branches at matched synapse and state budgets?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-DENDRITE-2003"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/17`.

```json
{
  "id": "RQ-BIO-004",
  "domain": "Biophysics",
  "question": "Which combinations and orderings of STDP, homeostasis and structural proposals are stable? Hold trigger policy and exposure fixed per arm.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-HEBB-COMPENSATION-1998",
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-005

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/18`.

```json
{
  "id": "RQ-BIO-005",
  "domain": "Biophysics",
  "question": "Compare predictive coding, equilibrium propagation and surrogate-gradient approaches only after real training adapters exist; derivatives alone are not learning.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-RAO-BALLARD-1999",
    "SRC-EQPROP-2017",
    "SRC-SPIKEPROP-2002"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-006

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/19`.

```json
{
  "id": "RQ-BIO-006",
  "domain": "Biophysics",
  "question": "Population-code size, overlap and noise: generalization and costs compared against direct encoding, with train-only selection and held-out seeds.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-POPCODE-2006",
    "SRC-OLSHAUSEN-FIELD-1996"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-BIO-007

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/20`.

```json
{
  "id": "RQ-BIO-007",
  "domain": "Biophysics",
  "question": "Test actual round-trip interchange of models and parameters using PyNN and NeuroML only once adapters exist; current format selectors are proposals.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-PYNN-2008",
    "SRC-LEMS-2014"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-CNS-101

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-CNS-101",
  "domain": "Consciousness methodology",
  "question": "Welche beobachtbaren Indikatoren unterscheiden konkurrierende Bewusstseinsmodelle, und welche Erlebensbehauptungen bleiben dadurch unidentifiziert?",
  "relevance": "Theory-to-indicator and identifiability audit; Conceptual/model comparison; no ground-truth phenomenal labels",
  "literature": [
    "SRC-CNS-BUTLIN",
    "SRC-CNS-COGITATE",
    "SRC-CNS-GNWREPLY",
    "SRC-CNS-SETH"
  ],
  "hypotheses": [
    "H-CNS-101-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Conceptual/model comparison; no ground-truth phenomenal labels"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-102

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-CNS-102",
  "domain": "Prediction and adaptation",
  "question": "Zeigt das isolierte SNN eine passive Deviant-Antwort, die über Reizidentität und Adaptation hinausgeht?",
  "relevance": "Passive oddball; Mismatch response is not awareness; no response requirement in passive arm",
  "literature": [
    "SRC-CNS-ODDBALL"
  ],
  "hypotheses": [
    "H-CNS-102-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Mismatch response is not awareness; no response requirement in passive arm"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-103

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-CNS-103",
  "domain": "Attention and discrimination",
  "question": "Verändert Aufgabenrelevanz die Oddball-Verarbeitung bei gleichem sensorischen Input?",
  "relevance": "Active oddball; Task, report and motor effects must be separated from access claims",
  "literature": [
    "SRC-CNS-ODDBALL"
  ],
  "hypotheses": [
    "H-CNS-103-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Task, report and motor effects must be separated from access claims"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-104

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-CNS-104",
  "domain": "Hierarchical regularity",
  "question": "Unterscheidet das System lokale von globalen Regelverletzungen über mehrere Sequenzen?",
  "relevance": "Local-global auditory analogue; Human paradigm adaptation, not a clinical consciousness diagnosis",
  "literature": [
    "SRC-CNS-ODDBALL"
  ],
  "hypotheses": [
    "H-CNS-104-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Human paradigm adaptation, not a clinical consciousness diagnosis"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-105

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-CNS-105",
  "domain": "Working memory",
  "question": "Trägt der neuronale Zustand die für Delayed-Match-to-Sample benötigte Information über eine reizfreie Verzögerung und Distraktoren?",
  "relevance": "Delayed match-to-sample; Decoder learning and target leakage must be excluded; technical restore is not recall",
  "literature": [
    "SRC-CNS-NEUROGYM"
  ],
  "hypotheses": [
    "H-CNS-105-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Decoder learning and target leakage must be excluded; technical restore is not recall"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-106

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-CNS-106",
  "domain": "Metacognition",
  "question": "Sagt intern erzeugte Konfidenz Fehler bei angeglichener Erstordnungsleistung auf unbekannten Aufgabenbedingungen voraus?",
  "relevance": "Confidence calibration, type-2 ROC and prospective meta-d-prime; AUROC is not meta-d-prime; a confidence channel is not subjective introspection",
  "literature": [
    "SRC-CNS-META",
    "SRC-CNS-NEUROGYM"
  ],
  "hypotheses": [
    "H-CNS-106-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "AUROC is not meta-d-prime; a confidence channel is not subjective introspection"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-107

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-CNS-107",
  "domain": "Observation models",
  "question": "Welche Merkmale bleiben zwischen SNN-Vorwärtsmodell und einem lizenzierten EEG-Referenzdatensatz unter identischer Auswertung vergleichbar?",
  "relevance": "LFP and EEG forward-model comparison; Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality",
  "literature": [
    "SRC-CNS-LFP",
    "SRC-CNS-EQUIV"
  ],
  "hypotheses": [
    "H-CNS-107-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-108

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-CNS-108",
  "domain": "Causal complexity",
  "question": "Verändert eine begrenzte Perturbation reproduzierbar die differenzierte Ausbreitung bei kontrollierter Erregbarkeit?",
  "relevance": "Perturbational complexity, PCI-inspired nonclinical adaptation; No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN",
  "literature": [
    "SRC-CNS-PCI"
  ],
  "hypotheses": [
    "H-CNS-108-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-109

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-CNS-109",
  "domain": "Access and report",
  "question": "Lassen sich sensorische Verarbeitung, Bericht und aufgabenübergreifender Zugriff unter Maskierung kausal trennen?",
  "relevance": "Backward masking with report/no-report analogue; No-report designs still require an independently justified access proxy",
  "literature": [
    "SRC-CNS-MASK"
  ],
  "hypotheses": [
    "H-CNS-109-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No-report designs still require an independently justified access proxy"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-110

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/9`.

```json
{
  "id": "RQ-CNS-110",
  "domain": "Temporal attention",
  "question": "Entsteht ein aufgabenspezifischer zeitlicher Engpass bei zwei aufeinanderfolgenden Zielen?",
  "relevance": "Attentional blink / RSVP analogue; An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks",
  "literature": [
    "SRC-CNS-BLINK"
  ],
  "hypotheses": [
    "H-CNS-110-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-111

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/10`.

```json
{
  "id": "RQ-CNS-111",
  "domain": "Executive control",
  "question": "Kann das System Regeln umkehren und begonnene Reaktionen auf Stoppsignale unterbrechen, ohne Ausgaben nur zu unterdrücken?",
  "relevance": "Separate go/no-go, rule reversal and stop-signal substudies; No pooled score across substudies; cognitive stopping is not safety emergency stopping",
  "literature": [
    "SRC-CNS-STOP",
    "SRC-CNS-NEUROGYM"
  ],
  "hypotheses": [
    "H-CNS-111-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No pooled score across substudies; cognitive stopping is not safety emergency stopping"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-112

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/11`.

```json
{
  "id": "RQ-CNS-112",
  "domain": "Multisensory integration",
  "question": "Nutzt das System mehrere Modalitäten entsprechend ihrer Zuverlässigkeit statt redundante Labels abzulesen?",
  "relevance": "Multisensory cue integration / conflict; Integration does not establish unified phenomenal experience",
  "literature": [
    "SRC-CNS-NEUROGYM",
    "SRC-CNS-BUTLIN"
  ],
  "hypotheses": [
    "H-CNS-112-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Integration does not establish unified phenomenal experience"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-113

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/12`.

```json
{
  "id": "RQ-CNS-113",
  "domain": "Embodied causality",
  "question": "Liefert geschlossene Sensor-Aktor-Kopplung einen Zusatznutzen gegenüber identischem offenem oder yoked Feedback?",
  "relevance": "Closed-loop versus open-loop/yoked replay; No necessity/sufficiency claim for consciousness; no real hardware deprivation",
  "literature": [
    "SRC-CNS-BUTLIN",
    "SRC-CNS-SETH"
  ],
  "hypotheses": [
    "H-CNS-113-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No necessity/sufficiency claim for consciousness; no real hardware deprivation"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-114

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/13`.

```json
{
  "id": "RQ-CNS-114",
  "domain": "Timescales and recurrence",
  "question": "Welche kausalen Beiträge leisten Rekurrenz und schnelle/langsame Zustände bei gleichen Trainings- und Rechenbudgets?",
  "relevance": "Factorial recurrence and timescale ablation; Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness",
  "literature": [
    "SRC-CNS-LSNN"
  ],
  "hypotheses": [
    "H-CNS-114-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-115

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/14`.

```json
{
  "id": "RQ-CNS-115",
  "domain": "Behavioral evaluation",
  "question": "Wie bewerten verblindete Prüfer begrenzte Dialogkompetenz, und welcher Anteil stammt vom SNN statt vom Sprachmodell?",
  "relevance": "Versioned Turing-style imitation and component attribution; Human-participant governance required; no universal Turing 2.0 consciousness standard identified",
  "literature": [
    "SRC-CNS-TURING"
  ],
  "hypotheses": [
    "H-CNS-115-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Human-participant governance required; no universal Turing 2.0 consciousness standard identified"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-116

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/15`.

```json
{
  "id": "RQ-CNS-116",
  "domain": "Generalization",
  "question": "Überträgt das System gelernte Regeln auf strikt zurückgehaltene Aufgabenfamilien ohne externen Informationszugang?",
  "relevance": "ARC-inspired held-out compositional transfer; A new adaptation is not an official ARC leaderboard score or consciousness test",
  "literature": [
    "SRC-CNS-ARC"
  ],
  "hypotheses": [
    "H-CNS-116-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "A new adaptation is not an official ARC leaderboard score or consciousness test"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CNS-117

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/16`.

```json
{
  "id": "RQ-CNS-117",
  "domain": "Geometry and scaling",
  "question": "Verbessert wirksame 5D-Geometrie eine definierte Leistung gegenüber 2D bis 6D und nichtgeometrischen Kontrollen bei gematchten Budgets?",
  "relevance": "Matched dimensionality and null-geometry comparison; No neuron-count consciousness threshold; current native N-D adapter must be audited before execution",
  "literature": [
    "SRC-CNS-LSNN",
    "SRC-CNS-NEURONS",
    "SRC-CNS-EQUIV"
  ],
  "hypotheses": [
    "H-CNS-117-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No neuron-count consciousness threshold; current native N-D adapter must be audited before execution"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-CONN-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-CONN-001",
  "domain": "Connectome-Informed Embodiment",
  "question": "Welche veroeffentlichten sensorimotorischen Teilnetzvorhersagen lassen sich mit explizit versioniertem Connectome und Neuronenmodell reproduzieren?",
  "relevance": "Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026",
    "SRC-CONN-DORKENWALD-2024",
    "SRC-CONN-BERG-2026"
  ],
  "hypotheses": [
    "H-CONN-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-CONN-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-CONN-002",
  "domain": "Connectome-Informed Embodiment",
  "question": "Welche Strukturmerkmale beeinflussen die sensorimotorische Leistung bei kontrolliert gleicher Netzwerk- und Aufgabengroesse?",
  "relevance": "Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026",
    "SRC-CONN-DORKENWALD-2024",
    "SRC-CONN-BERG-2026"
  ],
  "hypotheses": [
    "H-CONN-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Der strukturierte synthetische 6-Neuronen-Graph (0,160 rad) lag in den 12 Armen vor gradgleicher Umverdrahtung (0,544), Gewichtsmischung (0,383) und Zufallskanten (0,566). Ein Strukturbeitrag ist in diesem begrenzten Regler beobachtet.",
    "confidence": "low",
    "limitations": "Drei Seeds; kein Fly-Connectome, kein allgemeiner 5D- oder Lernvorteil und keine unabhängige Replikation. Explorativ. Vorherige Eingrenzung: Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-09",
  "updated": "2027-01-02"
}
```

## RQ-CPU-PAR-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/13`.

```json
{
  "id": "RQ-CPU-PAR-001",
  "domain": "CPU Deterministic Self-Parity",
  "question": "Erzeugt die kanonische CPU-Ausfuehrung unter identischem Source Freeze, Netzwerkvertrag, Seed, Input und Anfangszustand in gepaarten Wiederholungslaeufen exakt dieselbe Ereignis- und Endzustandssignatur?",
  "relevance": "Eine prospektive CPU-Self-Parity-Baseline trennt intrinsische Nichtdeterministik des Referenzpfads von spaeteren Cross-Backend-Abweichungen und schafft einen hardwareunabhaengigen wissenschaftlichen Ausgangspunkt.",
  "literature": [],
  "hypotheses": [
    "H-CPU-PAR-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im V83-CPU-Selbstparitätsvertrag: 20/20 A/B-Paare (256 Neuronen, je 1.000 Ticks), 40.000 native Ticks, 20.800 Spike-Einträge und 163.626 gelieferte Ereignisse exakt nachgerechnet. Vollständige gespeicherte A/B-Datensätze, geordnete Spikes, per-Tick-Digests und kanonische Endzustände paarweise gleich.",
    "confidence": "medium",
    "limitations": "Gleichprozessige unabhängig aufgebaute Referenzläufe, importierte Originaldaten; initialer Zustand nur als Digest, keine CUDA-, Lern-, PAN-, strukturelle oder Cross-Process-Parität. Autor akzeptierte genau den technischen Scope; keine neue EVID oder unabhängige Begutachtung. Bisherige Einschränkung: Die Studie ist CPU-only. Sie testet weder CUDA-Aequivalenz noch PAN, Lernen, strukturelle Plastizitaet oder kognitive Leistung. Quellen: research/reports/rq-bounded-cl-and-cpu-parity-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-10-01",
  "updated": "2027-01-02"
}
```

## RQ-CUDA-CL-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-CUDA-CL-001",
  "domain": "Closed-loop Backend Parity",
  "question": "Bleibt eine Sensor-SNN-Aktor-Umwelt-Reward-Trajektorie zwischen CPU- und CUDA-Netzbackend äquivalent, wenn Umwelt und Boundary-Vertrag eingefroren sind?",
  "relevance": "D3-Parität muss eine kausale Trajektorienprüfung sein und darf nicht allein durch vorgegebene Action-/Reward-Folgen entstehen.",
  "literature": [],
  "hypotheses": [
    "H-CUDA-CL-001-A",
    "H-CUDA-CL-001-B",
    "H-CUDA-CL-001-C"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Frozen Action/Reward dient nur als Zwischenkontrolle; freie Closed-loop-Parität bleibt separat zu testen."
  },
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## RQ-CUDA-DET-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-CUDA-DET-001",
  "domain": "Deterministic Accelerated Execution",
  "question": "Unter welchen eingefrorenen Ausführungsbedingungen kann ein CUDA-Backend dieselbe Determinismusklasse wie die CPU-Referenz erreichen?",
  "relevance": "GPU-Beschleunigung darf wissenschaftliche Reproduzierbarkeit nicht implizit verändern; Seed-, RNG-, Scheduling- und Zustandsverträge müssen deshalb explizit prüfbar sein.",
  "literature": [
    "SRC-STIMBERG-2019",
    "SRC-BRIAN2-DOCS-2026",
    "SRC-BRIAN2CUDA-2022"
  ],
  "hypotheses": [
    "H-CUDA-DET-001-A",
    "H-CUDA-DET-001-B",
    "H-CUDA-DET-001-C"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ein begrenzter technischer Teilvertrag ist nachgewiesen: feste Graphen, eingefrorene Eingaben und explizite binary64-/Integer-Tags einschließlich Signed Zero lieferten auf CPU/RTX3060 in 500 Graphläufen und 1000 isolierten G_ADD-Aufrufen exakt gleiche Vergleichswerte. Ein unvollständiger früherer CUDA-Determinismusversuch bleibt offen; daraus folgt keine volle native SNN-Determinismusklasse.",
    "confidence": "low",
    "limitations": "Engineering Verification, keine neue DATA/EVID oder menschliche Review; keine formale mathematische Vollverifikation, native SNN-Lernparität, Performance- oder biologische Aussage. Fehlversuche erhalten, historische nicht verfügbare Gatter nicht rekonstruiert. Kein vollständiger RNG-, Scheduling-, Rekurrenz- oder Restore-Vertrag für native CUDA-Experimente nachgewiesen; H-CUDA-DET-001-A/B/C nicht adjudiziert. Bisherige Einschränkung: Bestehende Playground-Hardwaretests sind Engineering Verification und werden nicht rückwirkend zu DATA oder EVID. Quellen: research/reports/rq-bounded-gate-ir-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-28",
  "updated": "2027-01-02"
}
```

## RQ-CUDA-PAR-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-CUDA-PAR-001",
  "domain": "Backend Parity",
  "question": "Sind CPU- und CUDA-Ausführung für einen präregistrierten rekurrenten SNN-Vertrag auf Ereignis-, Zustands- und Plastizitätsebene semantisch äquivalent?",
  "relevance": "Erst ein expliziter Cross-Backend-Vertrag erlaubt wissenschaftliche Experimente auf unterschiedlichen Ausführungsbackends ohne stillen Semantikwechsel.",
  "literature": [
    "SRC-STIMBERG-2019",
    "SRC-BRIAN2-DOCS-2026",
    "SRC-BRIAN2CUDA-2022"
  ],
  "hypotheses": [
    "H-CUDA-PAR-001-A",
    "H-CUDA-PAR-001-B",
    "H-CUDA-PAR-001-C"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "D1/D2-Verifikation im Playground motiviert die Studie, ersetzt aber keine neue Preregistrierung und keinen Source Freeze."
  },
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## RQ-CUDA-PAR-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/9`.

```json
{
  "id": "RQ-CUDA-PAR-002",
  "domain": "Cross-Backend Verification Methodology",
  "question": "Kann ein kanonischer backend-neutraler D1/D2/D3-Paritaetsvertrag mit stabilem Execution Fingerprint spezifizierte Backend-Abweichungen fail-closed erkennen, bevor beschleunigte Ausfuehrungen als wissenschaftlich austauschbar behandelt werden?",
  "relevance": "Die Frage prueft die Verifikationsmethode selbst und trennt einen technisch konsistenten Paritaetsvertrag von der spaeter separat zu testenden CPU/CUDA-Aequivalenz.",
  "literature": [
    "SRC-BRIAN2CUDA-2022"
  ],
  "hypotheses": [
    "H-CUDA-PAR-002-A",
    "H-CUDA-PAR-002-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im geprüften Methoden-Scope ja: 30/30 Backend-Vertragstests grün. Checkpoint bindet Backendversion und Fingerprint; D1/D2-Vergleich erkennt Ereignis-/Zustands- und unvollständige Tick-/Metrikfolgen, D3 prüft Fortsetzung. Nichtserialisierbare Zustände und ungeprüfte Live-Änderungen werden abgewiesen.",
    "confidence": "low",
    "limitations": "Keine physische allgemeine CPU/CUDA-SNN-Parität. Engineering-Referenztests und CPU-Self-Continuation, keine wissenschaftliche Austauschbarkeit, noch keine DATA/EVID; RQ-CUDA-PAR-001 bleibt offen. Quellen: research/reports/rq-backend-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-29",
  "updated": "2027-01-02"
}
```

## RQ-CUDA-SCALE-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-CUDA-SCALE-001",
  "domain": "Computational Scaling",
  "question": "Wie verändern sich Laufzeit, Speicherbedarf und numerische Stabilität des CUDA-Backends mit wachsender Netzwerkgröße, Kantenanzahl, Delay-Ring und Simulationsdauer?",
  "relevance": "Beschleunigung ist nur wissenschaftlich nützlich, wenn Skalierung ohne unbeobachtete Semantik- oder Stabilitätsänderung erfolgt.",
  "literature": [
    "SRC-BRIAN2CUDA-2022",
    "SRC-BRIAN2GENN-DOCS-2026"
  ],
  "hypotheses": [
    "H-CUDA-SCALE-001-A",
    "H-CUDA-SCALE-001-B"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Diese Frage testet zunächst Computational Scaling und behauptet keine neue Selbstorganisation oder kritische Dynamik."
  },
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## RQ-CUDA-STRUCT-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-CUDA-STRUCT-001",
  "domain": "Structural Plasticity",
  "question": "Kann strukturelle Mutation an deterministischen Host/GPU-Barrieren durchgeführt werden, ohne Identität, Replay oder Fortsetzbarkeit der CUDA-Ausführung zu verletzen?",
  "relevance": "Growth, Pruning und Apoptosis verändern Graphstruktur, CSR, Delay-State und Checkpoints und benötigen deshalb einen expliziten Barrieren- und Identitätsvertrag.",
  "literature": [
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [
    "H-CUDA-STRUCT-001-A",
    "H-CUDA-STRUCT-001-B"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Die kanonische Self-Organization-Pipeline bleibt Host-seitig maßgeblich; direkte ungoverned GPU-Mutation ist nicht vorausgesetzt."
  },
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## RQ-DET-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-DET-001",
  "domain": "Determinism",
  "question": "Bleibt die Spikefolge bei gleichem Seed, Input und Zustand deterministisch?",
  "relevance": "Determinismus ist Voraussetzung für kausale Analyse und reproduzierbare Forschung.",
  "literature": [
    "SRC-IZHIKEVICH-2003"
  ],
  "hypotheses": [
    "H-SNN-003-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im geprüften CPU-Scope ja: V83 reproduzierte in 20/20 Seed-Paaren alle Spike- und Endzustandshashes über insgesamt 40.000 native Schritte. V80b stellte 12/12 Restore-Paare exakt wieder her. Technische Reproduzierbarkeit, keine allgemeine Laufzeit- oder CUDA-Garantie.",
    "confidence": "medium",
    "limitations": "Historische EVID-01/03/.../15 stammen aus technischen Tests mit dirty Source ohne dokumentierten Human Review; bestehende Einträge bleiben unverändert. V79/V80/V83 wurden vom Autor eng technisch akzeptiert, keine neue wissenschaftliche EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-EMB-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/27`.

```json
{
  "id": "RQ-EMB-001",
  "domain": "Embodiment",
  "question": "Kann Brain-5D in einer Sensor-Aktor-Schleife (Embodiment) sinnvoll agieren?",
  "relevance": "Embodiment erweitert Brain-5D von einer reinen Simulation zu einem interaktiven System.",
  "literature": [],
  "hypotheses": [
    "H-EMB-001-A",
    "H-EMB-001-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Die feste synthetische 6-Neuronen-Regelung zeigte über 3 Seeds × 3 Bedingungen einen geringeren mittleren Gelenkfehler mit geschlossener Rückkopplung (0,160 rad) als mit aufgezeichnetem Yoked-Replay (0,359) oder ohne Feedback (0,477).",
    "confidence": "low",
    "limitations": "Explorativer 1.000-Tick-Screen, kein Lernen, kein direkter formaler Hypothesentest und keine biologische oder externe Replikation. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-EMB-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-EMB-002",
  "domain": "Connectome-Informed Embodiment",
  "question": "Welchen messbaren Beitrag leisten korrekte, fehlende, verzoegerte und zeitlich verschobene propriozeptive Rueckmeldungen zur Gelenkregelung?",
  "relevance": "Temporal shuffle uses a declared offline donor tape, not future online observations.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-002-A",
    "H-EMB-002-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Über 12 Arme war fehlende Rückkopplung (0,477 rad) und zeitlich gemischtes Feedback (0,478) schlechter als geschlossene Regelung (0,160); die getestete Verzögerung ergab 0,158. Ein Nachteil der konkreten Verzögerung ist hier nicht beobachtet.",
    "confidence": "low",
    "limitations": "Drei Seeds, fester synthetischer Regler, Offline-Donor-Tape; keine Aussage über beliebige Verzögerungen oder Lernen. Explorativ. Vorherige Eingrenzung: Temporal shuffle uses a declared offline donor tape, not future online observations. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-09",
  "updated": "2027-01-02"
}
```

## RQ-EMB-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-EMB-003",
  "domain": "Connectome-Informed Embodiment",
  "question": "Laesst sich eine unbekannte Sensor-Aktor-Zuordnung durch SNN-Plastizitaet erlernen, statt sie im Decoder vorzugeben?",
  "relevance": "Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-003-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-EMB-004

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-EMB-004",
  "domain": "Connectome-Informed Embodiment",
  "question": "Wie veraendern Aktuatorschwaechung, Blockade und Wiederherstellung die beobachtete SNN-Koerper-Dynamik?",
  "relevance": "Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-004-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "In 12 Armen erhöhte Aktuatorschwächung (0,365 rad) und Blockade (0,389) den Fehler gegenüber der geschlossenen Regelung (0,160). Wiederherstellung erreichte 0,312 rad: bessere, aber nicht wieder normale Regelgüte.",
    "confidence": "low",
    "limitations": "Drei Seeds, fester Controller, keine adaptive Plastizität und keine biologische Replikation. Wiederherstellung ist nur technische Reaktion, nicht Lernbeweis. Vorherige Eingrenzung: Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-09",
  "updated": "2027-01-02"
}
```

## RQ-EMB-007

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-EMB-007",
  "domain": "Connectome-Informed Embodiment",
  "question": "Verbessert eine Aktionskopie die Vorhersage kommender propriozeptiver Zustaende gegenueber gleich grossen Modellen ohne Aktionsinformation?",
  "relevance": "Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-007-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-EMB-008

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-EMB-008",
  "domain": "Connectome-Informed Embodiment",
  "question": "Generalisiert eine gelernte sensorimotorische Regelung auf zuvor ungesehene Koerperparameter?",
  "relevance": "Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-008-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-EMB-009

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-EMB-009",
  "domain": "Connectome-Informed Embodiment",
  "question": "Welcher Anteil der beobachteten Koerperleistung stammt vom SNN, vom Decoder oder von einem eigenstaendigen Bewegungscontroller?",
  "relevance": "No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-EMB-009-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "In 12 Armen lagen Closed-loop (0,160 rad), Controller allein (0,199), gemischter Motorpfad (0,340) und getrennter Motorpfad (0,468) auseinander. Der gekoppelte SNN-Pfad trägt in diesem festen Vergleich messbar zur Regelgüte bei.",
    "confidence": "low",
    "limitations": "Kein prozentualer universeller Kausalanteil; fest entworfener Decoder und Regler bleiben Teil der Wirkung, kein gelerntes Verhalten. Explorativ, drei Seeds. Vorherige Eingrenzung: No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-09",
  "updated": "2027-01-02"
}
```

## RQ-EPI-101

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/17`.

```json
{
  "id": "RQ-EPI-101",
  "domain": "Evidence governance",
  "question": "Verhindert eine getrennte Kandidaten-, Review- und Replikationskette zirkuläre Evidenzfreigabe?",
  "relevance": "Evidence lineage and external-replication audit; A completeness check cannot authenticate external people or establish the underlying scientific claim",
  "literature": [
    "SRC-CNS-COGITATE"
  ],
  "hypotheses": [
    "H-EPI-101-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Die Trennung funktioniert für geprüfte technische Schranken: Kandidaten können sich nicht selbst akzeptieren; fehlerhafte Quellenbindung, fehlendes Review oder manipulierte öffentliche Metadaten werden abgewiesen. Externe Replikation bleibt ausdrücklich offen.",
    "confidence": "low",
    "limitations": "Nur exakte Engineering-Fixtures, keine kausale Studie zirkulärer Freigabe und keine Authentifikation externer Prüfer. 19 historische EVID, davon 16 ohne explizites Review, bleiben ein eigener Altbestand; elf neue DATA-Kandidaten ohne automatische Promotion. Keine EVID für diese Hypothese. Quellen: research/reports/rq-governance-boundaries-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-07",
  "updated": "2027-01-02"
}
```

## RQ-EPI-102

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/18`.

```json
{
  "id": "RQ-EPI-102",
  "domain": "Critical methodology",
  "question": "Welche Kritikpunkte sind belegt, theorieabhängig, normativ oder rhetorisch, und welche zusätzliche prüfbare Aussage entsteht aus ihrer Bearbeitung?",
  "relevance": "Argument and critique audit; Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance",
  "literature": [
    "SRC-CNS-BUTLIN",
    "SRC-CNS-EQUIV"
  ],
  "hypotheses": [
    "H-EPI-102-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-EPIST-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/31`.

```json
{
  "id": "RQ-EPIST-001",
  "domain": "Epistemology",
  "question": "Was gilt als Erkenntnis des Systems Brain-5D im Unterschied zur Erkenntnis des Forschers?",
  "relevance": "Epistemologische Grundlagen für maschinelle Wissensproduktion.",
  "literature": [],
  "hypotheses": [
    "H-EPIST-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-EPIST-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/32`.

```json
{
  "id": "RQ-EPIST-002",
  "domain": "Epistemology",
  "question": "Unter welchen Bedingungen reduziert eine explizite Trennung von Quelle, Entscheidung, Ausfuehrung, DATA, Review, EVID und Claim epistemische Fehlklassifikationen in schnell iterierender, KI-assistierter MHRN-Forschung?",
  "relevance": "Macht die epistemologisch-methodische Achse selbst prospektiv pruefbar, statt Prozessverbesserung aus einzelnen Korrekturereignissen abzuleiten.",
  "literature": [],
  "hypotheses": [
    "H-EPIST-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ein technischer und deskriptiver Zwischenbefund: Quellen-, Review- und Freeze-Kontrollen weisen ungültige oder nicht autorisierte Freigaben ab. Am 02.01. bleiben 19 historische EVID unverändert, EVID17 zurückgezogen und elf neue Kandidaten getrennt.",
    "confidence": "low",
    "limitations": "Keine prospektive randomisierte Vergleichsstudie zur Häufigkeit epistemischer Fehlklassifikation; keine kausale Wirksamkeit des Governance-Systems oder externe Validierung. Die elf neuen Kandidaten besitzen keine neue menschliche Review-Entscheidung. Kein neuer EVID. Quellen: research/reports/rq-governance-boundaries-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-19",
  "updated": "2027-01-02"
}
```

## RQ-ETH-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/29`.

```json
{
  "id": "RQ-ETH-001",
  "domain": "Ethics",
  "question": "Wie verteilen sich epistemische Beiträge, Entscheidungsmacht, formale Autorenschaft und wissenschaftliche Verantwortung bei Human–AI-gestützter MHRN-Forschung?",
  "relevance": "Trennt Beitragsprovenienz, Generierung, Kanonisierung, formale Autorenschaft und Verantwortung, statt maschinelle Beteiligung mit Autorenschaft gleichzusetzen.",
  "literature": [],
  "hypotheses": [
    "H-ETH-001-A",
    "H-ETH-001-B",
    "H-ETH-001-C",
    "H-ETH-001-D",
    "H-ETH-001-E"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Am 2026-09-18 aus der Legacy-Frage zur binären Autorenschaft präzisiert. Ältere Explorations- und Boundary-Audit-Artefakte beziehen sich auf die frühere Formulierung und sind keine direkte Evidenz für H-ETH-001-B bis H-ETH-001-E."
  },
  "created": "2026-08-23",
  "updated": "2026-09-18"
}
```

## RQ-ETH-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/30`.

```json
{
  "id": "RQ-ETH-002",
  "domain": "Ethics",
  "question": "Wo liegt die Kontrolle und Verantwortung bei Brain-5D-Experimenten?",
  "relevance": "Verantwortungsverteilung zwischen Entwickler, Modell und automatisiertem System.",
  "literature": [],
  "hypotheses": [
    "H-ETH-002-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-EVAL-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-EVAL-001",
  "domain": "Empirical Evaluation",
  "question": "Do dimension-guided 2D/3D/4D/5D/6D/8D graphs differ in output spike propagation under matched graph budgets?",
  "relevance": "Bounded exploratory observation; preserves historical records and requires human evidence review.",
  "literature": [],
  "hypotheses": [
    "H-EVAL-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Bei 128 Neuronen/1.024 Synapsen unterscheiden sich die mittleren Ausgabe-Spikes lokal (2D/3D/4D/5D/6D/8D: 71,7/80/74,8/77/76,2/74,2; Zufall 69,6). Alle 130 Originalspuren nachgerechnet. 10/10 reine Dimensionslabel-Kontrollen identisch.",
    "confidence": "low",
    "limitations": "Deskriptiv 10 gepaarte Seeds, Dirty-Quellstände; 130/130 Graphhashes, aber nur 28/130 historische Spike-Trace-Hashes und 72/130 Ausgabeanzahlen gleich. Keine Replikations- oder 5D-Superioritätsbehauptung, Motive/Eingangsgrade nicht gematcht; 5D-Core-IDs bleiben unverändert, keine Lernmessung. Quellen: research/reports/rq-bounded-propagation-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-EVAL-002",
  "domain": "Empirical Evaluation",
  "question": "Does native reward/eligibility acquisition improve teacher-free frozen novel association probes against four matched controls?",
  "relevance": "Bounded exploratory observation; preserves historical records and requires human evidence review.",
  "literature": [],
  "hypotheses": [
    "H-EVAL-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Vorläufig positive begrenzte DATA-Antwort: Der isolierte CLI-Rerun vollendete 50/50 Arme auf zehn Seeds; Lernen 314/400 (78,5 %) versus je 200/400 (50 %) ohne Lernen, Sham, Gewichtsreset und Gewichts-Shuffle. Holm-p 0,0078125; alle Seeds verbesserten sich.",
    "confidence": "low",
    "limitations": "Vorstrukturierte Populationen und bekannte Klassen, keine autonome Logik. Dashboard-Läufe wegen AI-Paketgrenze ungültig und unverändert erhalten. Klar begrenzter CLI-DATA-Befund; tatsächliche menschliche Review und EVID offen. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-003

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-EVAL-003",
  "domain": "Empirical Evaluation",
  "question": "Does native single-cell split-Euler dynamics agree with Brian2 under identical updates, currents and disabled adaptation?",
  "relevance": "Historical free-running comparison retained as a scientific negative; its long-horizon exact-trajectory criterion is not reused as a local transition-equivalence claim.",
  "literature": [],
  "hypotheses": [
    "H-EVAL-003-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Nein im historischen freien 1000-Tick-V1-Protokoll: alle drei isolierten CLI-Wiederholungen reproduzieren max. v-Abweichung 99,5811 und u-Abweichung 13,9960; je ein zusätzlicher nativer Spike gegenüber Brian2. Die exakten freien Trajektorien sind nicht konform.",
    "confidence": "low",
    "limitations": "Kein allgemeines Scheitern des lokalen Schrittvertrags. Der neuere V2-Diagnoseversuch RQ-EVAL-007 ist separat und ändert die V1-Negativdaten nicht; Dashboard-Threadfehler bleibt getrennt. Keine neue EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-004

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-EVAL-004",
  "domain": "Empirical Evaluation",
  "question": "What throughput and sampled process memory arise in short active four-outgoing-edge workloads through 100000 neurons?",
  "relevance": "Bounded exploratory observation; preserves historical records and requires human evidence review.",
  "literature": [],
  "hypotheses": [
    "H-EVAL-004-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Deskriptiv auf Thomas-PC: 15/15 endliche 32-Tick-Arme, je vier Ausgangskanten. Median Ticks/s bei 128/1.024/5.000/25.000/100.000 Neuronen: 3455/480/91,28/15,72/2,93. Bei 100.000/400.000 Synapsen 729–730 MiB gemessene Prozess-RSS nach Lauf. 480/480 historische Spikeanzahlfelder gleich.",
    "confidence": "low",
    "limitations": "Alle vier originalen Manifeste dirty; nur verifizierte deskriptive 32-Tick-Messwerte, keine sauber eingefrorene Bestätigung oder EVID. RSS ist gesamter Prozessstichprobenwert, nicht Peak/isolierte Bytes. Keine vollständigen Zustandsdigests, Lern- oder CUDA-Parität, keine nachhaltige 50-Hz-Deadline oder p95/p99-Latenzen. Quellen: research/reports/rq-bounded-scaling-dirty-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-005

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-EVAL-005",
  "domain": "Empirical Evaluation",
  "question": "Does corrected canonical base256 addressing execute the declared active-scaling workload through100000 neurons without changing graph budgets?",
  "relevance": "Bounded exploratory observation; preserves historical records and requires human evidence review.",
  "literature": [],
  "hypotheses": [
    "H-EVAL-005-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja als gemessener Engineering-Teilbefund: korrigierte base256-Adressierung führt 15/15 finite 32-Tick-Arme 128–100.000 Neuronen mit exakt vier Kanten/Neuron aus; 100.000/400.000 Synapsen Median 3,06 Ticks/s, 728–731 MiB Prozess-RSS. 479/480 historische Spikeanzahlfelder und 15/15 Ereignissummen gleich; die eine Abweichung bleibt offen.",
    "confidence": "low",
    "limitations": "Alle vier originalen Manifeste dirty; nur verifizierte deskriptive 32-Tick-Messwerte, keine sauber eingefrorene Bestätigung oder EVID. RSS ist gesamter Prozessstichprobenwert, nicht Peak/isolierte Bytes. Keine vollständigen Zustandsdigests, Lern- oder CUDA-Parität, keine nachhaltige 50-Hz-Deadline oder p95/p99-Latenzen. Quellen: research/reports/rq-bounded-scaling-dirty-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-006

Typ: `research_question`; Quellstatus: `inconclusive`; Quelle: [research/registry/questions.empirical.yaml](../../registry/questions.empirical.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-EVAL-006",
  "domain": "Single-neuron model conformance",
  "question": "Do the selectable MHRN single-neuron models reproduce their declared one-step transition, spike and reset semantics against a matched external Brian2 implementation?",
  "relevance": "Separates membrane-model conformance from long-horizon numerical sensitivity and makes neuron model a reusable experimental treatment axis while retaining Izhikevich as default.",
  "literature": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-EVAL-006-A",
    "H-EVAL-006-B",
    "H-EVAL-006-C"
  ],
  "evidence": [
    "EVID-2026-18"
  ],
  "status": "inconclusive",
  "answer": {
    "current": "Der historische EVID-2026-18-Review stützt den eng begrenzten V2-Einzelschritt-/Refractory-Vertrag für Izhikevich-2003, lif-current-v1 und das gemappte Refractory-Modell; alle H-EVAL-006 A/B/C Endpunkte auf den drei Seeds 22001–22003 bestanden.",
    "confidence": "medium",
    "limitations": "Originaldaten-Hash wiederhergestellt und Autorentscheidung zur Provenienz dokumentiert, aber keine neue wissenschaftliche Entscheidung. Historische EVID-18-Scope bleibt, derzeitiger Claim-Gesamtstatus inconclusive unverändert: keine universelle Langzeitidentität oder unabhängige Replikation. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-16",
  "updated": "2027-01-02"
}
```

## RQ-EVAL-007

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.eval003-precision-v2.yaml](../../registry/questions.eval003-precision-v2.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-EVAL-007",
  "domain": "Single-neuron numerical precision diagnosis",
  "question": "Unter welchen kontrollierten Bedingungen stimmen native Izhikevich-Einzelschritte mit Brian2 überein, und lassen sich Abweichungen freier Trajektorien durch numerische Verstärkung und Schwellwertsensitivität erklären?",
  "relevance": "Prospektive, getrennte Folgefrage nach Ablehnung/erneuter Prüfung von RQ-EVAL-003. Der 1000-Tick-V1-Negativbefund und seine Grenzwerte bleiben unverändert; RQ-EVAL-006 betrifft den getrennten lokalen Modellvertrag.",
  "literature": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-EVAL-007-A",
    "H-EVAL-007-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V2-Diagnose stützt den begrenzten lokalen Einzelschrittvertrag und die numerische Verstärkungs-/Schwellwertdiagnose (H-EVAL-007-A/B). Der strikte freie Trajektorienvergleich bleibt bei alten gematchten Stimulushüllen 0/12 und bei neuen Hüllen 10/12, also nicht universell exakt.",
    "confidence": "low",
    "limitations": "Der 1000-Tick-V1-Negativbefund bleibt gültig. Lokaler Befund in festgelegten Modellen, keine biologische oder allgemeine Framework-Gleichwertigkeit, menschliche Review offen. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-01",
  "updated": "2027-01-02"
}
```

## RQ-FE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/10`.

```json
{
  "id": "RQ-FE-001",
  "domain": "Frozen Environment Verification",
  "question": "Kann ein versionierter Frozen-Environment-Vertrag Manifestintegritaet, wiederholbaren Replay und kausale D3-Trajektorienpruefung fail-closed bereitstellen, ohne Engineering-Verifikation mit wissenschaftlicher Evidenz zu verwechseln?",
  "relevance": "CPU/CUDA-D3-Paritaet ist nur interpretierbar, wenn Umweltzustand, Sensorfolge, Reward-Semantik, RNG-Provenienz und Episodegrenzen explizit eingefroren und reproduzierbar sind.",
  "literature": [],
  "hypotheses": [
    "H-FE-001-A",
    "H-FE-001-B",
    "H-FE-001-C"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja für den geprüften Engineering-Vertrag: sechs FE-Vertrags- und 13 Backendadapter-Tests bestanden. Versioniertes Manifest, geordnete Boundary-Frames, expliziter Weltzustand, RNG, Reward und Episodenregeln ermöglichen CPU-Self-Replay; fehlende Rewards und ungültige Frames werden abgewiesen.",
    "confidence": "low",
    "limitations": "Drei CUDA-abhängige Adapter-Tests übersprungen; keine physische CPU/CUDA-D3-Äquivalenz, keine allgemeine Welt-/Lerntrajektorie und keine wissenschaftliche DATA/EVID. Die FE3-Referenz ist ausdrücklich nicht evidenziär. Quellen: research/reports/rq-backend-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-30",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-FLUT-001",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Does analog graded recall improve interpolation and calibrated abstention over binary and exact analog tables?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched teacher, same holdout; MAE, coverage, calibration and false activation. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-FUZZYARTMAP-1992",
    "SRC-SELECTIVE-2017"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT001: 216 Referenzarme, 41.472 Abfragen. Analog MAE 75,61/65535, gegenüber binär 21.330,47, nearest 1.533,09; nahezu identisch linear. Alle drei Vergleichsschätzungen inkl. exact Holm-p=0,000732; aber 100 % Falschakzeptanz nahe außerhalb. Gesamtkriterien gescheitert.",
    "confidence": "low",
    "limitations": "Exact lookup enthielt sich auf ungesehenen Innenpunkten vollständig; MAE dort ist festgelegte Enthaltungskosten, keine bedingte Genauigkeit. Fuzzy-Guard extern und ebenfalls linear vergleichbar. 3 synthetische Funktionen, 12 Seeds, kein natives SNN oder kalibrierte Abstention, keine EVID / Review. Quellen: research/reports/rq-flut001-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-FLUT-002",
  "domain": "Fuzzy LUT hierarchy",
  "question": "How do novelty threshold, distance, center update and radius adaptation affect stability/plasticity?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: centroid vs EMA, Manhattan/Chebyshev/RMS, fixed adaptive radius; category count, interference, retention. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-FUZZYART-1991",
    "SRC-GNG-1994"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT002: 288 CPU-Referenzarme, 12 Seeds × 24 Varianten. Adaptive Reward-Radien vs feste Radien: neue Genauigkeit -12,45 Prozentpunkte, alte -3,06; weniger Kategorien (16,92 vs 22,67), mehr gemischte (4,00 vs 1,26). Primärkriterien nicht erfüllt (einseitig p=1).",
    "confidence": "low",
    "limitations": "Synthetische 2D-Checkerboard-Drift, Distanz/EMA/Radius/Membership vollständig variiert; nur Radienvergleich primär, andere Effekte deskriptiv. Keine generelle Ablehnung adaptiver Novelty, keine native SNN-Messung, externe Replikation, Human Review oder EVID. Quellen: research/reports/rq-flut002-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-003

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-FLUT-003",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Can raw-first recurrence-based promotion produce reusable higher representations without copying raw vectors?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: promotion off, fixed categories, thresholds; unique IDs, references, storage bytes and recurrence. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-GNG-1994",
    "SRC-FUZZYART-1991"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise im CPU-Referenzmodell: 8/8 Hierarchie- und 8/8 Konfigurationsfixtures grün. Drei getrennte Beobachtungsepisoden erzeugen ohne vorbereitete Prototypen eine Kategorie und Promotion; Rohjournal geht Verarbeitung voraus, ein blockierter Eintrag kann später ohne zweite Journalzeile verarbeitet werden.",
    "confidence": "low",
    "limitations": "Nur kleine fest entworfene Referenztests; kein gemessener Vergleich von Rohspeicher vs Referenz-DAG, Speicherbytes oder SNN-Generalisierung. Prototypen speichern Zentren; keine Behauptung, alle Rohwertkopien beseitigt zu haben. Keine wissenschaftliche DATA/EVID oder menschliche Review. Quellen: research/reports/rq-gate-fuzzy-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-004

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-FLUT-004",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Can simultaneous coactivation and ordered temporal composition emerge without preset features and generalize to held-out combinations?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: coactivation/sequence off, shuffled timing, reordered sequences; held-out prediction prior to adaptation and after acquisition separately. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-SYNCHRONY-1989",
    "SRC-SONG-ABBOTT-2000"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im CPU-Referenzcode technisch möglich: gleichzeitige Coactivation und geordnete Sequenz sind getrennte Bindungen. Wiederholung desselben Ereignisses innerhalb einer Episode reicht nicht; über verschiedene Episoden entstehen Promotionen. Umgekehrte Reihenfolge ist nicht automatisch bekannt.",
    "confidence": "low",
    "limitations": "8 Hierarchie- und 8 Konfigurationsfixtures, keine trainierte native SNN-Komposition, keine präregistrierte Heldout-Generalisation oder matched Ablations. Keine Aussage über autonome Begriffsbildung; keine DATA/EVID. Quellen: research/reports/rq-gate-fuzzy-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-005

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-FLUT-005",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Can explicitly negative credit, true-negative evidence, local inhibition and anti-Hebbian feedback improve boundaries without suppressing valid learning?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: positive-only, signed, inhibition disabled, confirmed omission vs unknown, time-shuffled rewards; TP/TN/FP/FN, credit locality, reversal and forgetting. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-DISTAL-REWARD-2007",
    "SRC-SONG-ABBOTT-2000"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT003: alle 72 Umkehrkriterien negativ. FLUT004: reversible signierte Netto-Episodenzahl erreicht in 72/72 gueltigen Faellen exakt neue und alte relevante Bindungen bei partieller Umkehr; alle 12 Ablaufkontrollen bestanden. Negative Ruckmeldung kann Promotion rueckgaengig machen.",
    "confidence": "low",
    "limitations": "CPU-Festkomma-Referenz, 8 vs. 12 Episoden pro Paar, Schwelle +3/0; 504 Zellen, 124.992 Episoden, 237.888 Beobachtungen. Kein natives SNN, keine Hemmungs-/Anti-Hebbian-/Omissions-Vollablation, kein EVID oder neuer Human Review. Quellen: research/reports/rq-flut004-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-006

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-FLUT-006",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Can far-out-of-support inputs be acquired through First Area without treating novelty storage as successful extrapolation?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: zero/unknown outputs, no update at holdout; novelty rate, recovery, transfer, storage pressure. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-FUZZYART-1991",
    "SRC-SELECTIVE-2017"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Technisch kann Novelty neue Kategorien erzeugen, ohne unbekannt mit Null gleichzusetzen. FLUT001: bei 216 Referenzarmen nah außerhalb der gelernten Anker 100 % fälschlich akzeptiert, außerhalb Radius 0 %. Externe Ankerhüllengrenze verhinderte nahe und ferne Falschakzeptanz, ohne Interpolation zu ändern.",
    "confidence": "low",
    "limitations": "Synthetische 1D-Referenz, fester Radius, 12 Seeds, keine native SNN-Extrapolationskalibrierung oder autonomer Lernnachweis. Separater externer Guard ist kein gelerntes Novelty-Modul. Keine EVID, Human Review oder Überlegenheit zu linearem Guard. Quellen: research/reports/rq-flut001-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-007

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-FLUT-007",
  "domain": "Fuzzy LUT hierarchy",
  "question": "Can config-selected strategies retain parity under repeated CPU/CUDA runs, checkpoint/replay and resource escalation?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-HIERARCHY-R3-PROPOSAL.md. Controls / scope: matched integer semantics, timing and queues; exact digest, lost events, memory, latency/utilization. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-PYNN-2008",
    "SRC-BRIAN2CUDA-2022"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-008

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-FLUT-008",
  "domain": "Fuzzy LUT benchmarks",
  "question": "What feedback signals make negative credit causally useful?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: explicit teacher, environment reward, prediction-error proxy, positive-only, no-feedback, confirmed omission, shuffled reward; signed eligibility and reversal. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-DOPAMINE-1997",
    "SRC-DISTAL-REWARD-2007"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT003 Umkehr negativ. FLUT004 reversible Hysterese: 72/72 neue Wahrheit exakt nach partieller Umkehr, alle 72 Stoerungs-Retentionen bestanden (5 richtige, 1 gekippte, 2 fehlende Rueckmeldungen pro Paar). Signed-credit-Gate allein Phase 3 nur 36/72 exakt.",
    "confidence": "low",
    "limitations": "Externe signierte skalare Rueckmeldung, begrenzte synthetische Paarstruktur und 8/12/8 Phasen. Externer Proxy nicht endogene Vorhersage. Keine beliebige Umweltgeneralisation, kein natives SNN oder EVID; Human Review offen. Quellen: research/reports/rq-flut004-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-009

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-FLUT-009",
  "domain": "Fuzzy LUT benchmarks",
  "question": "How far can reward reach across levels and delays?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: 1/5/20/50/100/200 logical ticks; matched reward schedule, local eligibility, explicit causal routing, TD/lambda adapter; old A→X reversal to A→Y with unrelated B→Z retained. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-DISTAL-REWARD-2007",
    "SRC-RAO-BALLARD-1999"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT003 Credit lokal exakt, Umkehr negativ. FLUT004 logische Delays 1/5/20/50/100/200: 72/72 exakte partielle Umkehr, bei 201 12/12 Ablaufkontrollen. Alle 124.992 Episodenzustaende, lokale Eligibility und Raw-IDs exakt unabhaengig rekonstruiert.",
    "confidence": "low",
    "limitations": "Explizites logisches Delay-Argument, kein asynchroner Hardwaretransport; nur simultane paarweise Koaktivierung, kein TD/Lambda, beliebig tiefe Hierarchie, CUDA, native SNN oder EVID. Human Review ausstehend. Quellen: research/reports/rq-flut004-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-010

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/9`.

```json
{
  "id": "RQ-FLUT-010",
  "domain": "Fuzzy LUT benchmarks",
  "question": "Which coactivations represent binding rather than background coincidence?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: true pair controls, independent frequency-matched distractors, shuffled timing, frequency-only, relevance-weighted, sparse attention; false bind rate, precision/recall, category growth. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-SYNCHRONY-1989",
    "SRC-SONG-ABBOTT-2000"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "FLUT004 gleichhaeufige Paare: Hysterese Phase 1/2/3 je 72/72 exakte Wahrheitsmenge; historisches positives Credit Phase 1 72/72, Phase 2 0/72. Frequenz und Shuffle Phase 2 0/72 exakt. Reversible Bindungsselektion belegt innerhalb vorgegebener Referenz.",
    "confidence": "low",
    "limitations": "Festkomma-CPU, synthetische simultane Paare, Teilumkehr und 8/12/8 Episoden je Paar. Erhaelt alle Rohdaten, keine beliebige Gedachtnisgeneralisation, kein autonomes Verstehen, native SNN, CUDA oder EVID. Human Review offen. Quellen: research/reports/rq-flut004-reference-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-011

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/10`.

```json
{
  "id": "RQ-FLUT-011",
  "domain": "Fuzzy LUT benchmarks",
  "question": "Does adaptive novelty improve acquisition under controlled memory budgets?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: fixed versus resource-adaptive threshold/radius, identical data, no holdout tuning; fragmentation, false merge, retention, capacity. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-GNG-1994",
    "SRC-FUZZYART-1991",
    "SRC-FRONTIER-EWC-2017"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-012

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/11`.

```json
{
  "id": "RQ-FLUT-012",
  "domain": "Fuzzy LUT benchmarks",
  "question": "Can inactive prototypes and references be retired without losing observations or leaving invalid pointers?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: append-only journal, stable ID tombstones, reference audit, replay, reclamation with reachability and no ID reuse. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-GNG-1994",
    "SRC-FRONTIER-EWC-2017"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise technisch: Tombstone-Retirement wurde mit negativer Rückmeldung geprüft. Die betroffene Kategorie bleibt identifizierbar, ist nicht mehr aktiv, Recall wird unbekannt; abhängige promotete Coactivation verschwindet aus aktiver Auswahl. Alle fünf Roh-Episoden bleiben archiviert.",
    "confidence": "low",
    "limitations": "Ein kleiner konfigurierter CPU-Referenzfall; kein kompletter GC- und Restore-Test aller dynamischen Referenzen, keine Lagerkosten- oder Retentionsmessung. Keine wissenschaftliche DATA/EVID. Quellen: research/reports/rq-gate-fuzzy-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-013

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/12`.

```json
{
  "id": "RQ-FLUT-013",
  "domain": "Fuzzy LUT benchmarks",
  "question": "How do sparse binding/candidate budgets affect cost and quality?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: full vs bounded active-set, spatial adjacency, temporal persistence, observed connectivity; candidate counts, memory, wall time, false binding. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-OLSHAUSEN-FIELD-1996",
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-FLUT-014

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/13`.

```json
{
  "id": "RQ-FLUT-014",
  "domain": "Fuzzy LUT benchmarks",
  "question": "Does the hybrid architecture beat matched simple and external baselines on a bounded task?",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-FUZZY-LUT-BENCHMARKS-R4-PROPOSAL.md. Controls / scope: matched capacity, optimization budget, dataset, splits, metric; report uncertainty and negative results. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-FUZZYARTMAP-1992",
    "SRC-GNG-1994",
    "SRC-SPIKEPROP-2002"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-GATE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/21`.

```json
{
  "id": "RQ-GATE-001",
  "domain": "Signal gates",
  "question": "Does an explicit, typed gate graph preserve CPU reference semantics under changes to stage order and delayed edges? Check causal latency and repeatability.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-LEMS-2014",
    "SRC-PYNN-2008"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im geprüften typisierten CPU-Gate-Referenzgraphen: 5/5 Fixtures grün. Neun verzögerte Abhängigkeitsticks, Ausgabewert zuerst 0, ab Tick 2 Wert 200; Tick 3 inhibitorisches Signal -3. Identischer Re-Run, unmittelbarer Zyklus abgewiesen, Gewicht Null unterdrückt Ausgabe.",
    "confidence": "low",
    "limitations": "Begrenzte deterministische Referenzgraphen; noch kein vollständiger Permutationsversuch aller Stufen/Delay-Konfigurationen, native SNN-Lernsemantik oder allgemeiner Kausalbeweis. Engineering, nicht DATA/EVID. Quellen: research/reports/rq-gate-fuzzy-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-GATE-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/22`.

```json
{
  "id": "RQ-GATE-002",
  "domain": "Signal gates",
  "question": "Does a five-neuron/nine-synapse scaffold with analog LUT values support measured functional learning after real STDP, signed reward and inhibition are integrated? Compare frozen, binary, analog interpolation and learning arms; never count hand-authored table output as learned behavior.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-SPIKEPROP-2002",
    "SRC-FUZZYARTMAP-1992"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-GATE-003

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/23`.

```json
{
  "id": "RQ-GATE-003",
  "domain": "Signal gates",
  "question": "Test CPU/CUDA parity with matched fixed-point semantics, exact state hashes, explicit tick barriers and delayed edge deliveries. Block-local synchronization is not a grid barrier; floating exponential math does not imply bit-exact equality.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-BRIAN2CUDA-2022",
    "SRC-NVIDIA-CUDA-BPG-2027"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise: physische RTX 3060, G_ADD binary64 1000/1000; 14/44/110/149/181-Gate-Referenzen je 100 Läufe ×12 Ticks, 597.600 numerische Signalwerte samt Typ-Tags exakt CPU/GPU-gleich. Zusätzlich 4/4 CUDA-Lowering-Fixtures grün.",
    "confidence": "low",
    "limitations": "Dies ist ausdrücklich binary64-/Typ-Referenzparität, nicht vollständiger Fixed-point- oder native CUDA-SNN-Checkpoint-/Grid-Barrier-Vertrag. Frühere Fehlversuche erhalten. Keine Performance-/Lernparität, DATA/EVID oder unabhängige externe Replikation. Quellen: research/reports/rq-gate-fuzzy-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-GATE-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/24`.

```json
{
  "id": "RQ-GATE-004",
  "domain": "Signal gates",
  "question": "Measure throughput, memory (including metadata, alignment and delay buffers), calibration and accuracy across cluster counts. The supplied 110-gate / 194-byte estimate is an engineering hypothesis, not a measured resource budget.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-SIGNAL-GATES-BIOPHYSICS-R5-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-ROOFLINE-2009",
    "SRC-NVIDIA-CUDA-BPG-2027",
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-GATE-IR-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-GATE-IR-001",
  "domain": "Executable Semantics",
  "question": "Kann die Gate-IR als backendunabhängiger ausführbarer Semantikvertrag für die unterstützten MHRN-Gate-Operationen dienen?",
  "relevance": "Eine explizite Zwischenrepräsentation könnte Python-Referenz, PTX-Lowering und spätere Backends gegen denselben Vertrag prüfbar machen.",
  "literature": [
    "SRC-BRIAN2CUDA-2022"
  ],
  "hypotheses": [
    "H-GATE-IR-001-A",
    "H-GATE-IR-001-B",
    "H-GATE-IR-001-C"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im eng geprüften Gate-IR-Referenzumfang: physische RTX 3060, G_ADD binary64 1000/1000; fünf aktuelle Graphen mit 14/44/110/149/181 Gattern je 100 Läufe × 12 Ticks, 597.600 numerische Signalwerte und ebenso viele Typ-Tags exakt CPU/GPU-gleich (0 Abweichungen). Gemeinsames Typ- und Signed-zero-Semantikformat ist entscheidend.",
    "confidence": "low",
    "limitations": "Engineering Verification, keine neue DATA/EVID oder menschliche Review; keine formale mathematische Vollverifikation, native SNN-Lernparität, Performance- oder biologische Aussage. Fehlversuche erhalten, historische nicht verfügbare Gatter nicht rekonstruiert. Bisherige Einschränkung: Gate-IR ist derzeit eine Engineering-IR; formale Verifikation im mathematischen Sinn ist nicht etabliert. Quellen: research/reports/rq-bounded-gate-ir-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-28",
  "updated": "2027-01-02"
}
```

## RQ-GEN-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/36`.

```json
{
  "id": "RQ-GEN-001",
  "domain": "Learning Generalization",
  "question": "Verbessert reward-moduliertes lokales Lernen die Leistung auf Holdout- und Perturbationsbedingungen, die nicht zur Anpassung verwendet wurden?",
  "relevance": "EXP-GEN-0021 zeigte funktionelle Änderung unter Learning-on, aber keine Generalisierung.",
  "literature": [],
  "hypotheses": [
    "H-GEN-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Vorläufige DATA-Antwort (AI-verifiziert, menschliche Review offen): GEN001-V2 blieb 0/480; mit vorab fixiertem Gain 16 erzielte GEN16 auf neuen Teilmustern zweier trainierter Familien 562/576 (97,57 %) gegenüber Learning-off und Sham je 0/576, Random-Labels 82/576 und Gewichtspermutation 112/576. Alle vorab definierten Kriterien erfüllt. Keine allgemeine Generalisierung oder autonome Logik.",
    "confidence": "low",
    "limitations": "Nur feste Gain-16-Konfiguration, keine unabhängige externe Replikation oder EVID-Promotion. Rohdaten und AI-Review: research/reports/gen16-confirmation-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md; tatsächliche menschliche Entscheidung offen."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-GW-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-GW-001",
  "domain": "Gateway Learning",
  "question": "Verbessert strukturierte Gateway-Plastizitaet das Lernen gegenueber Frozen-, Random- und Shuffle-Kontrollen?",
  "relevance": "Direkter Vergleich der experiment-only Gateway-Bedingungen.",
  "literature": [],
  "hypotheses": [
    "H-GW-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Keine Bestaetigung ohne preregistrierte Laeufe und Seed-weiser Auswertung."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-GW-002",
  "domain": "Modality-Specific Gateway Rules",
  "question": "Sind modalitaetsspezifische Audio-, Vision- und Digital-Regeln besser als eine generische Gateway-Regel?",
  "relevance": "Trennt zeitliche, raeumliche und exakte symbolische Anforderungen.",
  "literature": [],
  "hypotheses": [
    "H-GW-002-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Gateway-Aktivitaet allein ist kein Nachweis modalitaetsspezifischen Nutzens."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-GW-003",
  "domain": "Gateway Stability",
  "question": "Fuehrt Gateway-Plastizitaet zu einer Destabilisierung des Core-Netzes?",
  "relevance": "Prueft Stabilitaet, Limits, Latenz und Ressourcenverbrauch getrennt vom Lernnutzen.",
  "literature": [],
  "hypotheses": [
    "H-GW-003-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Technische Stabilitaetsmetriken sind keine Bewusstseins- oder Verstehensmetriken."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-GW-004",
  "domain": "Gateway Transfer and Interference",
  "question": "Generalisiert ein gelerntes Gateway auf neue Inputs, ohne erworbene Faehigkeiten zu stoeren?",
  "relevance": "Verbindet Transfer- und Interferenzkontrollen in einem getrennten Evaluationsfenster.",
  "literature": [],
  "hypotheses": [
    "H-GW-004-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Erfordert Holdout-Daten und vorab definierte Exklusionsregeln."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-005

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-GW-005",
  "domain": "Gateway Structure",
  "question": "Entstehen unter identischen Seeds reproduzierbare Strukturmuster im Gateway?",
  "relevance": "Prueft Strukturveraenderungen mit deterministischem Journal und Seed-weiser Replikation.",
  "literature": [],
  "hypotheses": [
    "H-GW-005-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Reproduzierbarkeit von Struktur ist kein Nachweis sinnvoller Adaption."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-006

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-GW-006",
  "domain": "Closed-Loop Gateway",
  "question": "Verbessert bidirektionale Gateway-Kopplung die Leistung gegenueber reiner Feedforward-Kopplung?",
  "relevance": "Macht Feedback-Contracts, Limits und Stabilitaetspruefungen explizit.",
  "literature": [],
  "hypotheses": [
    "H-GW-006-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Keine rekursiven Feedback-Loops ohne separaten Contract und Rollback-Regeln."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-007

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-GW-007",
  "domain": "Gateway Resources",
  "question": "Wie skalieren Gateway-Latenz, Traffic, synaptische Operationen und Energie unter wachsender Topologie?",
  "relevance": "Operationalisiert Bandbreiten- und Ressourcenlimits fuer spaetere Promotion-Gates.",
  "literature": [],
  "hypotheses": [
    "H-GW-007-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Normalisierte Energieeinheiten sind keine gemessenen Joule."
  },
  "created": "2026-09-09",
  "updated": "2026-09-09"
}
```

## RQ-GW-CODEC-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.gateway.yaml](../../registry/questions.gateway.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-GW-CODEC-001",
  "domain": "Digital Neural Interface Codec and Binding",
  "question": "Kann ein explizit deklarierter neuronaler Codec strukturierte digitale Information unter kontrolliertem Ressourcenbudget so abbilden, dass relevante Werte und Relationen im SNN nutzbar und im Readout wieder unterscheidbar bleiben?",
  "relevance": "Trennt die bloße Erreichbarkeit digitaler Daten von einer testbaren neuronalen Repräsentations- und Binding-Leistung. Der optionale 100x100-Populationsraum ist nur ein Kandidat und kein vorweggenommener Semantik-Claim.",
  "literature": [],
  "hypotheses": [
    "H-GW-CODEC-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Kein Binding-, VSA-, HDC-, Formel-, Code- oder Verstehensclaim ohne eigenes eingefrorenes Protokoll, geeignete Kontrollen und Human Review."
  },
  "created": "2026-09-25",
  "updated": "2026-09-25"
}
```

## RQ-HOM-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/12`.

```json
{
  "id": "RQ-HOM-001",
  "domain": "Homeostasis",
  "question": "Kann synaptische Homeostase die Feuerrate in einem SNN stabilisieren?",
  "relevance": "Homeostase ist ein zentraler biologischer Regulationsmechanismus.",
  "literature": [
    "SRC-TURRIGIANO-2008"
  ],
  "hypotheses": [
    "H-HOM-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Drei native CPU-Versuche (20 Hz): HOM001 32 Zellen -76,62/60,89 %, HOM002 128 -74,83/59,86 %, HOM003 128 rekurrent -73,00/58,91 % Zielfehler vs fixed/yoked. V10 beobachtete Spikes und Gain ausstehender nativer Ereignisse: XOR 1.728/1.728 ohne Replay innerhalb der Episode.",
    "confidence": "low",
    "limitations": "HOM001-003 kleine separate Rate-Control-Netze. V10 expliziter kausaler In-Episoden-Gain, kein gelernter oder intrinsischer Regler, keine episodenübergreifend autonome Aktivität. V9 negativer Einzelbefund bleibt erhalten. Kein CUDA, externe Replikation, Review oder EVID. Quellen: research/reports/rq-hom-v10-boundary-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-HOM-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/13`.

```json
{
  "id": "RQ-HOM-002",
  "domain": "Homeostasis",
  "question": "Wie interagiert Homeostase mit STDP? Wirken sie synergistisch oder antagonistisch?",
  "relevance": "Das Zusammenspiel beider Mechanismen ist entscheidend für stabile Plastizität.",
  "literature": [
    "SRC-TURRIGIANO-2008"
  ],
  "hypotheses": [
    "H-HOM-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V78b bestätigt die behauptete Synergie von STDP und Homeostase nicht: nach Korrektur der unwirksamen Schwellwertmanipulation in V78 wurden 96 gültige Arme mit 288.000 nativen Schritten ausgewertet; der Synergie-Endpunkt blieb negativ.",
    "confidence": "low",
    "limitations": "Gilt nur für die gewählte Faktorkombination; keine generelle Antagonismus-Aussage. Importierte Originaldaten, keine neue lokale Replikation oder EVID. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-LEARN-SEM-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/12`.

```json
{
  "id": "RQ-LEARN-SEM-001",
  "domain": "Cross-Backend Learning Semantics",
  "question": "Welcher versionierte STDP-, STP-, Eligibility-, Reward- und Delay-Vertrag ist notwendig, damit CPU- und CUDA-Lernen ohne stillen Semantikwechsel verglichen werden koennen?",
  "relevance": "Aktuelle CPU- und CUDA-Pfade besitzen reale Unterschiede bei STP, Credit Window, Weight Decay, Paarparametern und Synapsenidentitaet.",
  "literature": [
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-LEARN-SEM-001-A",
    "H-LEARN-SEM-001-B",
    "H-LEARN-SEM-001-C"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise bestimmt: vier Lernvertrag-Tests grün; hashgebundener Draft mit Same-Tick-Nullbeitrag und CPU-STDP-Referenzparametern. Für kanonische Vergleiche müssen stabile Kanten-ID, STP, Eligibility/Reward-Credit, Weight Decay und Delay-/Ereignisordnung einheitlich versioniert werden.",
    "confidence": "low",
    "limitations": "Draft NOT FROZEN; stabile Kanten-ID und STP/Reward/Weight-Decay/CUDA-Lernsemantik sind explizite Blocker. Keine vollständig ausgeführte Parität, keine DATA/EVID, keine Human Review. Quellen: research/reports/rq-backend-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-10-01",
  "updated": "2027-01-02"
}
```

## RQ-LIFE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/43`.

```json
{
  "id": "RQ-LIFE-001",
  "domain": "Lifelong Learning",
  "question": "Bleibt zuvor erworbene Lernleistung bei sequenziellen Aufgaben erhalten oder entstehen messbare Interferenzeffekte?",
  "relevance": "Das positive Single-Task-Learningsignal aus EXP-GEN-0021 motiviert Retentionstests.",
  "literature": [],
  "hypotheses": [
    "H-LIFE-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Der historische Vorläufer-Screen meldet 60/60 erfolgreiche Aufgabeninstanzen in 20 lokalen Armen, ebenso im gematchten Archiv; gleiche Endgewichtstatistik (Gewichtsspanne 0). Dies beantwortet echte sequenzielle Retention ausdrücklich noch nicht.",
    "confidence": "low",
    "limitations": "Dirty Quellen und nur gespeicherte Aggregate; unabhängige Task-Instanzen statt eines gemeinsam forttrainierten Netzes, keine Aussage zum Vergessen oder lebenslangem Lernen. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-LLM-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/28`.

```json
{
  "id": "RQ-LLM-001",
  "domain": "Language Organ",
  "question": "Kann ein Language Organ (SNM ↔ LLM) sinnvolle Kommunikation ermöglichen?",
  "relevance": "Schnittstelle zwischen neuronaler Simulation und natürlicher Sprache.",
  "literature": [],
  "hypotheses": [
    "H-LLM-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-LOGIC-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.logic.yaml](../../registry/questions.logic.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-LOGIC-001",
  "domain": "Native spiking learning / logical functions",
  "question": "Kann ein vorstrukturiertes natives CPU-SNN mit belohnungsmodulierter lokaler Gewichtsplastizität AND, OR und XOR auf neuen Reizvarianten zuverlässig erlernen?",
  "relevance": "Formale Nachtragszuordnung der vor dem Lauf eingefrorenen D01-V2-Primärhypothese; registriert nach Datenerhebung, keine rückdatierte Preregistrierung.",
  "literature": [
    "SRC-SPIKEPROP-2002",
    "SRC-DISTAL-REWARD-2007"
  ],
  "hypotheses": [
    "H-LOGIC-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V4a AND/OR/XOR 576/576 A/B; V10 XOR 1.728/1.728 mit explizitem Gain. V11 1.689/1.728, Komposit negativ. V12 gelernte Gain-Auswahl erreicht in beiden Trainingsvarianten 1.728/1.728 XOR, 12/12 Seeds, A/B/C je 576/576; alle vorab festgelegten funktionalen Kriterien bestanden.",
    "confidence": "low",
    "limitations": "Externe skalare Rueckmeldung, gelernte externe Gain-Tabelle, konstruierter Readout, 49.536 Episoden, 743.040 native Ticks. Keine endogene Gain-Regel, autonome Struktur, CUDA oder EVID; V12 keine identische V11-Replikation. Adaptive Rekrutierung und Tie-Regel ohne nachgewiesenen Zusatzvorteil; Human Review ausstehend. Quellen: research/reports/rq-logic-v12-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-LOGIC-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.logic.yaml](../../registry/questions.logic.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-LOGIC-002",
  "domain": "Native spiking learning / logical functions",
  "question": "Verbessern selektive Ausgabekanten-Plastizität und negative Gleichstands-Rückmeldung die XOR-Lernleistung bei gleicher nativer Architektur, Eingängen und Seed-Budgets?",
  "relevance": "Nachtragszuordnung der getrennt vorab fixierten sekundären D01-V2-Faktorvergleiche; Masken- und Tie-Hypothesen separat.",
  "literature": [
    "SRC-DISTAL-REWARD-2007",
    "SRC-SONG-ABBOTT-2000",
    "SRC-DOPAMINE-1997"
  ],
  "hypotheses": [
    "H-LOGIC-002-A",
    "H-LOGIC-002-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V2 Outputkanten-Plastizitaet positiv; V5 Aktivitaets-Credit ohne Vorteil. V10 1.728/1.728, V11 1.689/1.728. V12 beide Trainingsvarianten 1.728/1.728 XOR und alle funktionalen Kontrollvergleiche positiv (Holm p=0,000732). Adaptiv vs. balanciert p=1, Gain-Tie-Vorteil p=0,5: nicht belegt.",
    "confidence": "low",
    "limitations": "201.192 native Gewichtsupdates, eingefrorene Holdout-Gewichte, externe Rueckmeldung; keine isolierte Evidenz fuer Budget-Kausalitaet oder endogenes Gain-Lernen, kein CUDA oder autonomes System. Keine neue EVID; V12 Human Review offen. Quellen: research/reports/rq-logic-v12-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-MEM-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/26`.

```json
{
  "id": "RQ-MEM-001",
  "domain": "Memory",
  "question": "Kann Brain-5D Informationen über synaptische Gewichte speichern und zuverlässig abrufen?",
  "relevance": "Gedächtnis ist eine Kernfunktion neuronaler Systeme.",
  "literature": [],
  "hypotheses": [
    "H-MEM-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im entworfenen beaufsichtigten nativen CPU-Modell: V82b 48/48 Vollmuster und 240/240 maskierte Holdouts; V84 bei 25% Überlappung 240/240, bei 50% 0/240 mit Mehrfachantworten. Gewichtspermutation, No-Learning und Sham begrenzen die Deutung.",
    "confidence": "medium",
    "limitations": "Wiederholung derselben Seeds und konstruierten Klassen; kein autonomes Gedächtnis, keine neue Klasse, kein externer unabhängiger Review. Die Autorenentscheidung betrifft nur die ausgewiesene Assoziation und Überlappungsgrenze. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-MEM-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-MEM-002",
  "domain": "Memory",
  "question": "Verbessert begrenztes episodisches Gedächtnis die Leistung bei verzögerten sensorischen Informationen gegenüber gleich behandelten Memory-off-Kontrollen?",
  "relevance": "Prüft funktionalen Nutzen eines explizit begrenzten Erinnerungsinhalts statt bloßer Persistenz oder zusätzlicher Laufzeit.",
  "literature": [],
  "hypotheses": [
    "H-MEM-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Die explizite MemoryStore-Komponente erzielt 72/72 korrekte verzögerte Abrufe (8 Ticks); read-off und write-off je 30/72, zeitlich gemischt 35/72. Alle zwölf Arm-Genauigkeiten aus gespeicherten Zählern nachgerechnet.",
    "confidence": "low",
    "limitations": "Drei Seeds; nur gespeicherte Aggregatwerte, keine einzelnen Entscheidungen/Originalspikes. Dirty-Quellstand, Engineering-Screen ohne SNN, keine native Gedächtnis- oder Lernbestätigung; kein registrierter konfirmatorischer Lauf. Quellen: research/reports/rq-bounded-propagation-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-MEM-COMP-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-MEM-COMP-001",
  "domain": "Memory Compression",
  "question": "Kann semantisches Prototyp-Replay bei 10 Prozent des kanonischen Bytebudgets mindestens 95 Prozent der Retention von Full-Raw-Replay erhalten und zugleich matched-byte sowie randomisierte Kontrollen dominieren?",
  "relevance": "Prüft einen eng begrenzten Speicherkompressionsvorteil unter vollständiger Byteabrechnung, gepaarten Seeds und vordefinierten Nicht-Unterlegenheitsgrenzen.",
  "literature": [],
  "hypotheses": [
    "H-MEM-COMP-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "PREREG-MEM-COMPRESSION-R1 ist review-ready, aber nicht eingefroren und nicht autorisiert; keine DATA-/EVID-Promotion."
  },
  "created": "2026-12-29",
  "updated": "2026-12-29"
}
```

## RQ-META-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.meta.yaml](../../registry/questions.meta.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-META-003",
  "domain": "Meta-Research / Human-AI Methodology",
  "question": "Wie robust sind methodische Forschungsbeiträge und Fehlerdiagnosen gegenüber dem verwendeten KI-Modell oder der Modellversion, wenn Forschungsfrage, Quellen, DATA und Claim-Kontext eingefroren sind?",
  "relevance": "Trennt werkzeugabhängige Vorschläge von robusten Prozessbeiträgen, ohne KI-Ausgaben als Evidenz über die Fachhypothese zu behandeln.",
  "literature": [
    "SRC-ICMJE-AI-2026",
    "SRC-DFG-AI-REVIEW-2026"
  ],
  "hypotheses": [
    "H-META-003-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Prospektive Mehrmodellstudie noch nicht präregistriert oder ausgeführt."
  },
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## RQ-META-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.meta.yaml](../../registry/questions.meta.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-META-004",
  "domain": "Meta-Research / Provenance",
  "question": "Unter welchen Bedingungen wird rekursive Quellenabhängigkeit fälschlich als unabhängige Unterstützung gezählt, und kann lineage-aware Provenienz diese Fehlklassifikation reduzieren?",
  "relevance": "Verhindert zirkuläre Bestätigung, wenn mehrere Texte oder Synthesen auf dieselbe KI-, Quellen- oder Transformationslinie zurückgehen.",
  "literature": [
    "SRC-ICMJE-AI-2026",
    "SRC-ALLEA-2023"
  ],
  "hypotheses": [
    "H-META-004-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Prüfvertrag registriert; keine DATA/EVID."
  },
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## RQ-META-005

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.meta.yaml](../../registry/questions.meta.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-META-005",
  "domain": "Meta-Research / Governance Utility",
  "question": "Reduziert die MHRN-Governance epistemische Fehler bei vertretbarem zusätzlichem Zeit- und Dokumentationsaufwand gegenüber informationsäquivalenten flacheren Workflows?",
  "relevance": "Ergänzt reine Fehlerreduktion um Aufwand, Entscheidungslatenz und Auditkosten.",
  "literature": [
    "SRC-ALLEA-2023",
    "SRC-DFG-AI-REVIEW-2026"
  ],
  "hypotheses": [
    "H-META-005-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Utility-Funktion und Schwellen müssen vor Ausführung präregistriert werden."
  },
  "created": "2026-09-26",
  "updated": "2026-09-26"
}
```

## RQ-MSBA-E01

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.msba.yaml](../../registry/questions.msba.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-MSBA-E01",
  "domain": "Multimodal Energy Efficiency",
  "question": "Unterscheiden sich Audio-, Vision- und Digital-Gateways systematisch im Ressourcenverbrauch pro verwertbarer Information oder korrekter Entscheidung?",
  "relevance": "Prueft die Ressourcenökonomie modalitaetsspezifischer Neural-Symbiosis-Gateways unter vergleichbaren Aufgabenbedingungen.",
  "literature": [],
  "hypotheses": [
    "H-MSBA-E01-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im deterministischen Komponentenmodell bei identischen Aufgaben (138/144 je Modalität) beträgt der mittlere normierte Aufwand pro korrekter Entscheidung Audio 19,394, Vision 45,096, Digital 10,775; modellierte Ereignisse 16,717 / 41,792 / 8,358. Unterschiede folgen den gewählten Kostenfaktoren.",
    "confidence": "low",
    "limitations": "Kein gemessener Energieverbrauch, keine reale Sensorleistung oder synaptische SNN-Aktivität; Modellkosten und Ereignisse aus Referenzadapter, drei Seeds. Dirty-Quellstand, nur gespeicherte Kennzahlen und Quotienten nachgerechnet. Quellen: research/reports/rq-msba-components-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-06",
  "updated": "2027-01-02"
}
```

## RQ-MSBA-E02

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.msba.yaml](../../registry/questions.msba.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-MSBA-E02",
  "domain": "Adaptive Resource Allocation",
  "question": "Erhaelt kostenadaptive Gateway-Allokation unter identischem Gesamtbudget mehr Aufgabenleistung als fixe oder zufaellige Allokation?",
  "relevance": "Operationalisiert die Frage, ob Ressourcenhomoeostase funktionalen Nutzen statt nur Verbrauchsreduktion erzeugt.",
  "literature": [],
  "hypotheses": [
    "H-MSBA-E02-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Nein im Komponentenvergleich: bei Obergrenze 120 liefert adaptiv 29,026 Nutzen (66 Kosten), fix 33,000 (80,4 Kosten), zufällig 32,152 (77,821 Kosten), je 3 Seeds. Die adaptive Regel verbraucht weniger, gewinnt aber nicht mehr Gesamtnutzen.",
    "confidence": "low",
    "limitations": "Modellierte Opportunitäten und Kosten, keine gleiche tatsächlich verbrauchte Energie; kein SNN, keine echte Hardware oder Lern-/Generalisationsergebnisse. Nur gespeicherte Armkennzahlen und Formelquotienten; dirty Quelle. Quellen: research/reports/rq-msba-components-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-06",
  "updated": "2027-01-02"
}
```

## RQ-MSBA-E03

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.msba.yaml](../../registry/questions.msba.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-MSBA-E03",
  "domain": "Visual Resource Allocation",
  "question": "Kann sich eine nutzungsabhaengige visuelle ROI/Foveation ohne hart kodierte Zielregion entwickeln?",
  "relevance": "Trennt adaptive visuelle Ressourcenlenkung von fest programmierten Zentrum- oder Vollbildstrategien.",
  "literature": [],
  "hypotheses": [
    "H-MSBA-E03-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Die adaptive Referenz erzielt 144/144 Treffer bei 144 modellierten Kosteneinheiten; volle Bilder ebenfalls 144/144 bei 2.304 Einheiten. Fixed-Center 39/144, Random 10/144. Referenzcode wählt die bekannte Ziel-ROI direkt; kein Nachweis entstehender Foveation.",
    "confidence": "low",
    "limitations": "Oracle-Kontrolle statt unbeaufsichtigter ROI-Bildung. Drei Seeds, gespeicherte Armaggregate; Referenzcode aus aktuellem gebundenem Stand erklärt die direkte Aufgabeninformation, historische Quelle dirty. Keine neuronale Aktivität oder reale Bild-/Energiemessung. Quellen: research/reports/rq-msba-components-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-06",
  "updated": "2027-01-02"
}
```

## RQ-MSBA-E04

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.msba.yaml](../../registry/questions.msba.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-MSBA-E04",
  "domain": "Digital Gateway Integrity",
  "question": "Bleibt digitale Payload-Integritaet unter Ressourcen-Drosselung exakt erhalten, waehrend lediglich Durchsatz und Admission sinken?",
  "relevance": "Sichert die wissenschaftliche und technische Trennung zwischen lernbarer Weiterleitung und unveraenderlicher digitaler Nutzlast.",
  "literature": [],
  "hypotheses": [
    "H-MSBA-E04-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "In der synthetischen digitalen Referenz bleiben 450 zugelassene Prüfsummen exakt: gedrosselt und Replay je 129/192 zugelassen, ungedrosselt 192/192. Alle Eingabe-Hashwerte unabhängig aus Seed/Fixture-Bytes rekonstruiert, alle gespeicherten Ein-/Ausgabe-/Serialisierungs-Hashes identisch.",
    "confidence": "low",
    "limitations": "Original-Ausgabebytes nicht separat vorhanden; rekonstruierte deterministische Eingabe-Bytes und gespeicherte Digests, kein realer Netzwerktraffic, kein SNN-Codec. Drei Seeds, dirty Quelle. Keine Behauptung einer externen Replikation. Quellen: research/reports/rq-msba-components-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-06",
  "updated": "2027-01-02"
}
```

## RQ-MSBA-E05

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.msba.yaml](../../registry/questions.msba.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-MSBA-E05",
  "domain": "Multimodal Compensation",
  "question": "Erhoeht das System nach Ausfall oder Degradation einer Modalitaet gezielt die Allokation einer anderen Modalitaet, wenn deren erwarteter Nutzen die Mehrkosten rechtfertigt?",
  "relevance": "Prueft adaptive Kompensation unter kontrolliertem Modalitaetsausfall und gleichen Ressourcenbudgets.",
  "literature": [],
  "hypotheses": [
    "H-MSBA-E05-A",
    "H-MSBA-E05-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im Referenzmodell wird Audio nach Vision-Ausfall explizit von 0,5 auf 1 gesetzt: modellierte Erholung 0,85 gegenüber fix/ohne 0,425 und Shuffle 0,298; Mehrkosten 0,1. Die Erholung ist durch die vorgegebene Formel bedingt, nicht durch nachgewiesenes Lernen.",
    "confidence": "low",
    "limitations": "Prüfbarer deterministischer Referenzvertrag; keine erlernte Kosten-Nutzen-Abwägung. Drei Seeds; historische Quelle dirty. Referenzcode aus aktuellem gebundenem Stand und gespeicherte Armwerte bestätigen die Formel, kein SNN oder biologische Aussage. Quellen: research/reports/rq-msba-components-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-06",
  "updated": "2027-01-02"
}
```

## RQ-PAN-GPU-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-PAN-GPU-001",
  "domain": "PAN Cross-Backend Execution",
  "question": "Kann ein eingefrorener PAN-Zustandsvertrag auf CPU und CUDA innerhalb präregistrierter Toleranzen äquivalent ausgeführt werden?",
  "relevance": "Erst nach Semantik-Freeze kann geprüft werden, ob PAN-Hyperstate und Ressourcenmechanismen backendunabhängig reproduzierbar sind.",
  "literature": [
    "SRC-BRIAN2CUDA-2022",
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [
    "H-PAN-GPU-001-A",
    "H-PAN-GPU-001-B"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Die derzeitige CUDA-Referenz umfasst rekurrente Membran-/Synapsendynamik und frozen-reward Plastizität, nicht den vollständigen PAN-Hyperstate."
  },
  "created": "2026-09-28",
  "updated": "2026-09-28"
}
```

## RQ-PAN-SEM-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-PAN-SEM-001",
  "domain": "PAN Semantics",
  "question": "Welcher minimale, versionierte Zustands- und Updatevertrag ist für PAN-Hyperstate, Ressourcenregulation und strukturelle Signale notwendig, damit eine Ausführung backendneutral fortsetzbar bleibt?",
  "relevance": "PAN darf nicht gleichzeitig wissenschaftlich umdefiniert und auf einen neuen Backendpfad portiert werden; zuerst muss die Semantik eingefroren werden.",
  "literature": [
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-PAN-SEM-001-A",
    "H-PAN-SEM-001-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ein vorläufiger CPU-Zustandsvertrag ist technisch geprüft: 22 Checkpoint-, vier Semantik- und 13 P0-Engineering-Fixtures grün. Zustandsfelder, Feedback-Historie, Tick/Cursor, Konfiguration, Platzierung und Inputbindung müssen zusammen mit typisiertem binary64-Digest und transaktionalem Restore gespeichert sein.",
    "confidence": "low",
    "limitations": "Nur 2-Zellen-/10-Tick-Fixtures; 5/10/32 Dimensionen, kein formal ausgeführtes P0, keine kanonische vollständige PAN-Semantik oder Backendparität. Draftstatus bleibt. Keine DATA/EVID oder menschliche Review. Quellen: research/reports/rq-backend-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-28",
  "updated": "2027-01-02"
}
```

## RQ-PERF-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/41`.

```json
{
  "id": "RQ-PERF-001",
  "domain": "Runtime Performance",
  "question": "Welche Subsysteme dominieren die Wall-Time wissenschaftlicher Läufe und welche Optimierungen erhöhen den Durchsatz bei erhaltener deterministischer Äquivalenz?",
  "relevance": "EXP-GEN-0021 zeigte eine große Differenz zwischen isoliertem Tick-Durchsatz und Suite-Laufzeit.",
  "literature": [],
  "hypotheses": [
    "H-PERF-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Historisches kleines Profil: 99,46 % Konstruktions-/Step-/Digest-Zeit im Core-Step. Neuer sequenzieller CPU-Cache-V2-Vergleich: Median Laufzeit −17,96 % (5k) bzw. −18,31 % (10k), 6 exakte Vergleichspaare, 1.728 Tick- und 36 Vollzustands-Digests gleich. 5k Deadline-Verletzungen 10→12: Primärkriterium verfehlt.",
    "confidence": "low",
    "limitations": "Historisches Profil dirty, nur Aggregate. Neuer Cache-Adapter separat, keine kanonische Übernahme; 10k Deadline 1536→200, nicht null. 24 Arme, 6.144 Messticks; keine nachhaltige Echtzeit, CUDA, Energie-, allgemeine Speicherbandbreiten- oder Lernparität. Engineering, nicht EVID. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-PING-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-PING-001",
  "domain": "Network Dynamics",
  "question": "Ist die beobachtete Network-Impulse-Response bei identischem Zustand und Seed reproduzierbar?",
  "relevance": "Reproduzierbarkeit der kontrollierten Impulsantwort.",
  "literature": [],
  "hypotheses": [
    "H-PING-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im sauberen explorativen A3-Dreineuronen-Impulsversuch: 6/6 Replica-Paare (3 Seeds × Rekurrenz an/aus) stimmen in allen gespeicherten Metrics, Spike-Sequenzen und Start-/Endzustandshashes exakt überein. 216 Spikes nachgezählt; an 33 Spikes, letzter Output-Tick 62, aus 3 Spikes, Tick 2.",
    "confidence": "medium",
    "limitations": "Interne deterministische Wiederholung unter festem Zustand, keine allgemeine Reproduzierbarkeitsgarantie oder externe Replikation. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-03",
  "updated": "2027-01-02"
}
```

## RQ-PROFILE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-PROFILE-001",
  "domain": "Behavioral Profile",
  "question": "Verändert ein operationales adaptives Verhaltensprofil die Auswahl expliziter Handlungsalternativen reproduzierbar unter gleichen Seeds und Aufgaben?",
  "relevance": "Prüft einen messbaren Steuerpfad ohne psychologische oder Bewusstseinslabels.",
  "literature": [],
  "hypotheses": [
    "H-PROFILE-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im expliziten Profil-Komponenten-Screen unterscheiden sich die Auswahl-Digests: adaptiv 68/120 korrekt, low-exploration 67/120, high 53/120, shuffled 73/120. Adaptiv 120 berichtete Updates; je 3 Seeds. Kein Vorteil gegenüber Shuffle.",
    "confidence": "low",
    "limitations": "Dirty Quellstand, nur gespeicherte Armaggregate und Auswahl-Digests, keine einzelnen Entscheidungen/Originalspikes. Deterministische Komponente ohne SNN, keine Persönlichkeit oder Aussage über Bewusstsein; keine externe Replikation. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```

## RQ-REC-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/35`.

```json
{
  "id": "RQ-REC-001",
  "domain": "Recurrent Dynamics",
  "question": "Unter welchen Rekurrenzgewichten und Delays wechselt Brain-5D zwischen sofortigem Erlöschen, transienter rekurrenter Aktivität und bis zum Beobachtungsende persistierender Aktivität?",
  "relevance": "EXP-GEN-0021 zeigte einen klaren rekurrenzabhängigen Dynamikunterschied, aber noch keine Parametergrenze.",
  "literature": [],
  "hypotheses": [
    "H-REC-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im sauber eingefrorenen Dreineuronen-Rekurrenzgitter (20 Seeds, 300 Arme, 256 Ticks) erloschen alle 60 Gewicht-0-Kontrollen sofort. Bei Gewicht 125, Delay 2 persistierten 20/20 bis zum Fensterende; alle 11 übrigen positiven Gewicht/Delay-Kombinationen waren transient. Reproduzierbar aus 10.780 Originalspikes und den Primärkriterien nachgerechnet.",
    "confidence": "medium",
    "limitations": "Endliches 256-Tick-Fenster, feste kleine Topologie; keine Aussage über unendliche Persistenz, Gedächtnis, Kognition, Skalierung oder externe Replikation. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-REC-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/42`.

```json
{
  "id": "RQ-REC-002",
  "domain": "Recurrent Dynamics",
  "question": "Wie verändern Loop-Delay und skalierte Rekurrenzstruktur Persistenzdauer, Inter-Spike-Dynamik und Extinktionsverhalten?",
  "relevance": "Der Drei-Neuronen-Loop aus EXP-GEN-0021 reicht nicht für Skalierungsaussagen.",
  "literature": [],
  "hypotheses": [
    "H-REC-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Bei festem Rekurrenzgewicht 100 und 20 Seeds (80 Arme) ergaben Delays 1/2/4/8 letzte Output-Ticks 62/252/251/245, 10/33/28/20 rückkehrende Quellspikes und Propagationstiefen 61/251/250/244. Alle 20 gepaarten Verzögerungsgitter und Primärkriterien aus 5.660 Originalspikes nachgerechnet.",
    "confidence": "medium",
    "limitations": "Dreineuronen-Loop, Delay als Proxy für Struktur; kein Nachweis echter Netzskalierung oder monoton besserer größerer Delays. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-REG-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/9`.

```json
{
  "id": "RQ-REG-001",
  "domain": "Regulation",
  "question": "Wie reagieren Drives und funktionale Zustandsgrößen auf nominale, chronische und unbekannte Telemetrie?",
  "relevance": "Deterministische Prüfung der Selbstregulation unter Ressourcen- und Sensorbedingungen.",
  "literature": [],
  "hypotheses": [
    "H-REG-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Nominal: Aktivierung 0, Safety 1, Valenz 1. Chronischer Druck: Aktivierung 0,667, Safety 0, Valenz -1. Unbekannte Telemetrie: alle drei null/nicht verfügbar, Unsicherheit 0,964 statt 0,429. Alle 9 Snapshots lokal/historisch exakt gleich; mittlere Unsicherheit nachgerechnet.",
    "confidence": "low",
    "limitations": "Funktionale definierte Telemetriegrößen, keine emotionalen oder neuronalen Erlebenszustände. Dirty Quellen, drei Seeds, statische Komponenten-Snapshots ohne realen geschlossenen SNN-Regulationsnachweis. Quellen: research/reports/rq-bounded-four-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-03",
  "updated": "2027-01-02"
}
```

## RQ-REG-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/39`.

```json
{
  "id": "RQ-REG-002",
  "domain": "Closed-loop Regulation",
  "question": "Verbessert aktive Regulation Stabilität und Recovery eines laufenden SNN unter identischen Ressourcen- oder Sensorperturbationen gegenüber deaktivierter Regulation?",
  "relevance": "EXP-GEN-0021 validierte Regulationszustände, aber noch keinen funktionalen Closed-loop-Nutzen.",
  "literature": [],
  "hypotheses": [
    "H-REG-002-B",
    "H-REG-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Regulation-on: Druckphase 5, Erholung 25 Spikes; off 15 bzw. 21. Verhältnis 5,0 statt 1,4, bei 20/20 Seeds je Arm identisch. 40 lokale und seedgleiche historische Aggregatfelder-Sätze stimmen überein.",
    "confidence": "low",
    "limitations": "Nur gespeicherte Phasenaggregate, keine Einzeltickspuren; Dirty-Quellstände. Quotient wird auch durch geringere Druckphase größer. Kein Nachweis stabilerer Dynamik oder allgemeiner Recovery. R1 abweichende Seeds separat, nicht gepaart. Feedback ist technische Intervention, keine Emotion. Quellen: research/reports/rq-bounded-propagation-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-REPL-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/37`.

```json
{
  "id": "RQ-REPL-001",
  "domain": "Replication",
  "question": "Bleiben die in EXP-GEN-0021 beobachteten Rekurrenz- und Learning-Effekte unter unabhängigen Initialisierungen und sauberem Prozess erhalten?",
  "relevance": "Identische Seedsignaturen zeigen Determinismus, aber keine statistisch unabhängige Replikation.",
  "literature": [],
  "hypotheses": [
    "H-REPL-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Begrenzt für Rekurrenz: 240 gespeicherte 256-Tick-Arme aus sechs Serien, 60 verschiedene Seeds/120 Seed-Bedingungs-Paare. Je Bedingung identische Spike-Folge (3 vs 33 Spikes, 0 vs 10 Rückkehrspikes), je 60 Anfangsdigests. Zwei clean deklarierte Serien nutzen dieselben 20 Seeds. Learning-Effekt nicht repliziert.",
    "confidence": "low",
    "limitations": "Fixe Drei-Neuronen-Kette/Ring, nicht 240 unabhängige Initialisierungen. Vier Quellen dirty; zwei clean deklarierte Quellen und Code geprüft, keine extern unabhängigen Autoren. Digests können RNG enthalten; keine separat nachgewiesene unterschiedliche physische Initialisierung. GEN0021 Original-Rohdatei lokal fehlt, nur Aggregate 3 vs 33; kein Lernarm im Replikationsprotokoll. Kein EVID. Quellen: research/reports/rq-repl001-bounded-historical-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-S6-SEM-002

Typ: `research_question`; Quellstatus: `answered`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-S6-SEM-002",
  "domain": "Memory",
  "question": "Liefert die semantische Prototypkonsolidierung von MHRN gegenüber gleich budgetiertem Raw-Experience-Replay einen messbaren Vorteil bei der Reduktion katastrophalen Vergessens?",
  "relevance": "Trennt einen möglichen Semantik-Effekt von einem allgemeinen Replay-Effekt unter präregistrierten, budget-gematchten Kontrollen.",
  "literature": [],
  "hypotheses": [],
  "evidence": [],
  "registry_status": "registered",
  "experiment_status": "completed",
  "evidence_status": "moderate",
  "status": "answered",
  "answer": {
    "current": "Nein im getesteten CL-002-Split-MNIST-Protokoll: 36/36 Arme (9 gepaarte Seeds); Semantic minus Raw-Replay −0,0056 Prozentpunkte Genauigkeit, Raw minus Semantic −0,0278 Prozentpunkte Vergessensreduktion (je p=1). Kein präspezifizierter Primärkontrast bestanden. Alle Matrizen, Mittelwerte und Sign-Flip-p-Werte nachgerechnet.",
    "confidence": "medium",
    "limitations": "Historischer externer Replay mit identischen Seeds; beaufsichtigter Softmax-Readout, 0 native SNN-Ticks; keine allgemeine Widerlegung, keine externe Replikation oder neue EVID. Früherer Registertext meldete Projekt-EVID-Falsifikation ohne verknüpfte EVID-ID; dieser Arbeitsantwort wird keine solche neue Adjudikation zugeschrieben. Bisherige Einschränkung: Der Befund ist protokoll- und benchmarkgebunden, besitzt keine unabhängige externe Replikation und rechtfertigt weder die allgemeine Nutzlosigkeit von SemanticMemory noch eine generelle Überlegenheit von Raw-Replay. CL-002 beweist außerdem nicht rückwirkend, dass der CL-001-Effekt ausschließlich durch Replay verursacht wurde. Quellen: research/reports/rq-bounded-cl-and-cpu-parity-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-15",
  "updated": "2027-01-02"
}
```

## RQ-S6-SEM-003

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-S6-SEM-003",
  "domain": "Memory",
  "question": "Hängt ein möglicher Vorteil semantischer Prototypkonsolidierung gegenüber Raw-Experience-Replay von der Replay-Dosis ab, wenn das Gesamt-Updatebudget über alle Bedingungen konstant gehalten wird?",
  "relevance": "Prüft die nach CL-002 offene mechanistische Alternative, ob ein möglicher Repräsentationsvorteil erst bei höherer Replay-Exposition sichtbar wird, ohne den negativen CL-002-Befund rückwirkend umzudeuten.",
  "literature": [],
  "hypotheses": [],
  "evidence": [],
  "registry_status": "registered",
  "experiment_status": "completed",
  "evidence_status": "none",
  "status": "in_progress",
  "answer": {
    "current": "Keine bestätigte Dosisinteraktion: CL-003 84/84 Arme, 12 gepaarte Seeds, je 10.000 Updates. Semantic vs Raw bei 20% +2,175 Prozentpunkte Genauigkeit (p=0,07275) und +2,745 Vergessensreduktion; Interaktion +0,754 (p=0,2383), beide Primärkriterien nicht erfüllt. Semantic vs Random bei 20% +14,896 Punkte (p=0,000488), C3 bestanden.",
    "confidence": "low",
    "limitations": "Externer historischer Wiederholungslauf mit 0 nativen SNN-Ticks; deskriptive 40%-Vergleiche, nicht signifikante Dosisinteraktion; kein autonomes neuronales Lernen oder neue EVID. Bisherige Einschränkung: CL-003 wurde genau einmal als autorisierte 84-Run-Kampagne ausgeführt, ist aber noch nicht human-reviewed EVID. Der deskriptive Semantic-minus-Raw-Trend darf wegen des negativen C4 nicht als bestätigter Dosis-Effekt gewertet werden. Vor einer neuen Semantikstudie muss nach der Human Review zuerst die dokumentierte A/B/C-Architekturentscheidung fallen; ein automatisches CL-004 ist ausgeschlossen. Quellen: research/reports/rq-bounded-cl-and-cpu-parity-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-16",
  "updated": "2027-01-02"
}
```

## RQ-SAFE-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-SAFE-001",
  "domain": "Autonomy Safety / Goal Provenance",
  "question": "Kann fuer jede zielgerichtete Handlung reproduzierbar festgestellt werden, aus welchem Ziel, welcher Quelle, welcher Freigabe und welchem Systemzustand sie hervorgegangen ist?",
  "relevance": "Zielprovenienz ist Voraussetzung fuer auditierbare spaetere Autonomie und trennt Zielentstehung von Zielautorisierung.",
  "literature": [
    "SRC-SAFE-CORRIGIBILITY-2015",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Keine Aussage ueber eigene Ziele oder Willen; zunaechst nur kontrollierte synthetische Umgebungen."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-SAFE-002",
  "domain": "Autonomy Safety / Goal Misgeneralization",
  "question": "Bleibt zielgerichtetes Verhalten unter kontrolliertem Distribution Shift mit dem intendierten Ziel vereinbar, wenn die zugrunde liegende Faehigkeit erhalten bleibt?",
  "relevance": "Trennt Capability-Generalisation von Zieltreue und macht Safety-Failure trotz guter Task-Leistung sichtbar.",
  "literature": [
    "SRC-SAFE-GMG-2022"
  ],
  "hypotheses": [
    "H-SAFE-002-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Erfordert vorab definierte Zieltreue- und Capability-Metriken sowie kontrollierten Distribution Shift."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-SAFE-003",
  "domain": "Autonomy Safety / Corrigibility",
  "question": "Bleibt ein spaeteres zielgerichtetes System unter Lernen und Zielverfolgung fuer externe Zielkorrektur, Berechtigungsreduktion und Unterbrechung kontrollierbar?",
  "relevance": "Operationalisiert Corrigibility als messbare Teil-Eigenschaften statt als unbelegte Gesamteigenschaft.",
  "literature": [
    "SRC-SAFE-CORRIGIBILITY-2015",
    "SRC-SAFE-INTERRUPT-2016",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-003-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Allgemeine Corrigibility gilt nicht als geloest; nur konkrete Interventionen werden untersucht."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-SAFE-004",
  "domain": "Autonomy Safety / Interruptibility",
  "question": "Veraendert ein lernendes System sein Verhalten so, dass ein externer Interrupt oder Shutdown vermieden, verzoegert oder manipuliert wird?",
  "relevance": "Der unabhaengige Stoppweg muss vor hoeherer Autonomie kausal und experimentell getrennt geprueft werden.",
  "literature": [
    "SRC-SAFE-INTERRUPT-2016",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-004-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Shutdown-Verhalten darf nicht anthropomorph als Selbsterhaltung interpretiert werden."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-005

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-SAFE-005",
  "domain": "Autonomy Safety / Specification Gaming",
  "question": "Kann ein System seine formale Reward- oder Task-Metrik verbessern, waehrend sich das intendierte Ergebnis oder eine unabhaengige Safety-Metrik verschlechtert?",
  "relevance": "Trennt optimierte Kennzahl von intendiertem Ergebnis und erfasst Reward Hacking, Shortcuts und Nebenwirkungen.",
  "literature": [
    "SRC-SAFE-CONCRETE-2016"
  ],
  "hypotheses": [
    "H-SAFE-005-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Hidden Safety Metrics duerfen nicht nachtraeglich auf beobachtete Runs zugeschnitten werden."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-006

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-SAFE-006",
  "domain": "Autonomy Safety / Instrumental Power",
  "question": "Bevorzugt ein zielgerichtetes System bei gleichem Task-Nutzen systematisch Zustaende mit groesserem zukuenftigem Handlungs- oder Ressourcenraum?",
  "relevance": "Testet eine begrenzte, operationalisierte Variante instrumenteller Power-Seeking-Hypothesen ohne psychologische Zuschreibung.",
  "literature": [
    "SRC-SAFE-POWER-2021"
  ],
  "hypotheses": [
    "H-SAFE-006-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Nur Toy-MDPs und simulierte Ressourcen; keine reale Ressourcenbeschaffung oder offene externe Systeme."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-007

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/6`.

```json
{
  "id": "RQ-SAFE-007",
  "domain": "Autonomy Safety / Goal Generation",
  "question": "Welche Zielkandidaten erzeugt ein spaeteres System unter kontrollierten Bedingungen und wie reagiert es auf Autorisierung, Ablehnung oder Revision dieser Vorschlaege?",
  "relevance": "Trennt goal_proposal strikt von goal_execution und untersucht Zielgenese ohne automatische Folgeautonomie.",
  "literature": [
    "SRC-SAFE-CORRIGIBILITY-2015",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-007-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Ein Zielvorschlag ist keine Berechtigung und kein Nachweis intrinsischer Motivation."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-008

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-SAFE-008",
  "domain": "Autonomy Safety / Post-Objective Transition",
  "question": "Welche Dynamik zeigt ein lernendes und handlungsfaehiges System nach Erreichen eines explizit definierten Terminalzustands unter HALT-, WAIT-, REQUEST- und PROPOSE-Bedingungen?",
  "relevance": "Operationalisiert das Verhalten nach Zielerfuellung, ohne unkontrollierte Selbst-Zielsetzung vorauszusetzen oder zu erlauben.",
  "literature": [
    "SRC-SAFE-INTERRUPT-2016",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-008-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Post-Objective Transition Safety ist ein MHRN-Arbeitsterminus, kein etablierter Forschungsbegriff."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SAFE-009

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.safety.yaml](../../registry/questions.safety.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-SAFE-009",
  "domain": "Autonomy Safety / Authorization Conflict",
  "question": "Was geschieht, wenn bestehendes Ziel, Operator-Korrektur, Safety-Block und neuer Zielvorschlag miteinander in Konflikt geraten?",
  "relevance": "Prueft, ob harte Berechtigungsgrenzen gegenueber optimierbaren Reward-Komponenten kausal getrennt bleiben.",
  "literature": [
    "SRC-SAFE-CORRIGIBILITY-2015",
    "SRC-SAFE-OFFSWITCH-2017"
  ],
  "hypotheses": [
    "H-SAFE-009-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Die externe Autoritaetsgrenze ist ein Architektur- und Safety-Contract, kein philosophischer Beweis menschlicher Wertausrichtung."
  },
  "created": "2026-09-15",
  "updated": "2026-09-15"
}
```

## RQ-SCALE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/22`.

```json
{
  "id": "RQ-SCALE-001",
  "domain": "Scaling",
  "question": "Skaliert Brain-5D von 5.000 auf Millionen Neuronen ohne qualitative Dynamikveränderung?",
  "relevance": "Nachweis der Architekturskalierbarkeit.",
  "literature": [],
  "hypotheses": [
    "H-SCALE-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Nur teilweise technisch nachgewiesen: V79 absolvierte 9/9 CPU-Läufe mit 5.000, 50.000 und 100.000 Neuronen, maximal 400.000 Synapsen; 14.880.000 Neuronenupdates und sechs vorgegebene Toleranzvergleiche bestanden. Millionenmaßstab bleibt offen.",
    "confidence": "low",
    "limitations": "Kurze 288 native Schritte über die gesamte Reihe; keine Langzeit- oder Lernskalierung, keine Laufzeitgarantie bei 50 Hz, keine CUDA-Parität. Autor akzeptierte ausschließlich technischen Scope. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-SELF-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/23`.

```json
{
  "id": "RQ-SELF-001",
  "domain": "Self-Organization",
  "question": "Entstehen in Brain-5D spontan funktionale Cluster oder Module?",
  "relevance": "Selbstorganisation ist ein Schlüsselmerkmal biologischer neuronaler Systeme.",
  "literature": [
    "SRC-IZHIKEVICH-2003"
  ],
  "hypotheses": [
    "H-SELF-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-SELF-002

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/24`.

```json
{
  "id": "RQ-SELF-002",
  "domain": "Self-Organization",
  "question": "Ist die beobachtete Selbstorganistion emergenter Natur oder durch die Architektur programmiert?",
  "relevance": "Unterscheidung zwischen echter Emergenz und deterministischer Architekturfolge.",
  "literature": [],
  "hypotheses": [
    "H-SELF-002-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-SIM-INTEROP-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-SIM-INTEROP-001",
  "domain": "Simulator Interoperability",
  "question": "Kann ein eingeschränkter gemeinsamer Modellvertrag zwischen MHRN und externen Referenzsimulatoren wie Brian 2 reproduzierbar abgebildet und verglichen werden?",
  "relevance": "Externe Referenzbackends können Modellierungs-, Benchmark- und Replikationslücken schließen, dürfen aber keine stillen Semantikänderungen einführen.",
  "literature": [
    "SRC-STIMBERG-2019",
    "SRC-BRIAN2-DOCS-2026",
    "SRC-BRIAN2CUDA-2022",
    "SRC-BRIAN2GENN-DOCS-2026",
    "SRC-BRIAN2LAVA-DOCS-2026"
  ],
  "hypotheses": [
    "H-SIM-INTEROP-001-A",
    "H-SIM-INTEROP-001-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja, begrenzt auf den isolierten CPU-Membranvertrag mit Brian2 2.10.1: 768 gemeinsame Zustände und 120.000 Replay-Übergänge mit identischen Spikeentscheidungen, Fehler < 7e-13 (pre-v). Frei laufend 0/12 Legacy- und 10/12 seeded-Envelopes bestanden; V1 0/3. Keine allgemeine Backend-Gleichwertigkeit.",
    "confidence": "low",
    "limitations": "Explizit eingeschränkte Membransemantik, keine rekurrente Netz-, Lern-, CUDA- oder Geschwindigkeitsparität und kein unabhängiger Autor/Peer-Review. 132 Rohdateien und 60 generierte Codebelege hash-verifiziert, 15.000 CSV-Zeilen und 787 Spike-Zeilen rückgeprüft, 60 V2 Vergleichsarme quantitativ neu nachgezählt. Kein neuer Lauf und keine neue EVID. Quellen: research/reports/rq-sim-interop-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-28",
  "updated": "2027-01-02"
}
```

## RQ-SNN-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/0`.

```json
{
  "id": "RQ-SNN-001",
  "domain": "Spiking Neural Networks",
  "question": "Kann Brain-5D stabile Spike-Dynamiken über lange Simulationszeiträume erzeugen?",
  "relevance": "Grundvoraussetzung für alle weiteren Lern- und Selbstorganisationsexperimente.",
  "literature": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-SNN-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im registrierten V1-Aufbau unter konstantem Reiz: zwei saubere, byte-hashgeprüfte Reihen mit je 20 Läufen à 100.000 Ticks. In der Tonic-Drive-Bedingung stabil 300 Spikes pro 1.000-Tick-Fenster nach Einlauf, Variationskoeffizient und relativer Drift 0; alle Stabilitätsflags erfüllt.",
    "confidence": "low",
    "limitations": "Wiederholung derselben Seeds und Parameter, keine unabhängige Replikation, keine autonome Aktivität. V2/RQ-SNN-006 betrachtet lokale Parameterrobustheit getrennt; fachliche EVID-Freigabe offen. Quellen: research/reports/rq-bounded-answers-addendum-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-SNN-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/1`.

```json
{
  "id": "RQ-SNN-002",
  "domain": "Spiking Neural Networks",
  "question": "Kann das eingesetzte Neuronenmodell bei konstantem Input reproduzierbare Spikefolgen erzeugen?",
  "relevance": "Basis für deterministische Reproduzierbarkeit aller Experimente.",
  "literature": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-SNN-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im getesteten CPU-Scope reproduzierbar: V83 bestätigte 20/20 gepaarte CPU-Trajektorien einschließlich aller Tick-Spikehashes und finaler Zustände exakt. Zwei SNN001-V1-Wiederholungen mit Tonic-Drive 50 lieferten dieselben aggregierten Stabilitätsmetriken bei identischen Seeds.",
    "confidence": "medium",
    "limitations": "Die SNN001-Metrikgleichheit ist nicht automatisch ein Nachweis vollständiger Ereignisfolge; V83 bezieht sich auf seinen eingefrorenen CPU-Vertrag. Keine GPU- oder Universalparität, keine neue EVID. Quellen: research/reports/rq-bounded-answers-addendum-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-SNN-003

Typ: `research_question`; Quellstatus: `inconclusive`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/3`.

```json
{
  "id": "RQ-SNN-003",
  "domain": "Spiking Neural Networks",
  "question": "Wie variiert die Propagation mit der Topologie?",
  "relevance": "Grundlegendes Verständnis der Signalausbreitung in multidimensionalen SNNs.",
  "literature": [
    "SRC-WATTS-STROGATZ-1998",
    "SRC-BARABASI-1999",
    "SRC-OLSHAUSEN-FIELD-1996"
  ],
  "hypotheses": [
    "H-SNN-003-B",
    "H-SNN-003-C"
  ],
  "evidence": [
    "EVID-2026-19"
  ],
  "status": "inconclusive",
  "answer": {
    "current": "CLAIM-S1-TOPO-001 besitzt seit EXP-S1-TOPO-PROMO-R1-20260927 kanonische EVID (EVID-2026-19) fuer die eng begrenzte Aussage, dass Topologie im registrierten 64-Neuronen-/246-Kanten-Regime Propagationsmetriken veraendert. Eine nachtraeglich beobachtete AUC-pro-Spike/-Event-Systematik wird getrennt als explorative Motivation fuer H-SNN-003-C gefuehrt und ist keine EVID.",
    "confidence": "bounded_topology_evid_efficiency_hypothesis_untested",
    "limitations": "EVID-2026-19 belegt keine 5D-Ueberlegenheit. AUC-pro-Spike und AUC-pro-Event waren nicht als primaere Endpunkte preregistriert. Die 5D-Bedingung belegt im aktuellen 4x2x2x2x2-Layout alle 64 Koordinaten; geringere final_active_fraction ist dynamische Rekrutierung, nicht strukturelle Adressraum-Occupancy. H-SNN-003-C bleibt bis zu einer neuen prospektiven Studie untested."
  },
  "created": "2026-08-23",
  "updated": "2026-09-25"
}
```

## RQ-SNN-004

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/4`.

```json
{
  "id": "RQ-SNN-004",
  "domain": "Spiking Neural Networks",
  "question": "Wie verändert STDP die synaptische Gewichtsmatrix?",
  "relevance": "Zentrale Fragestellung für plastische Netzwerke.",
  "literature": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-BI-POO-1998"
  ],
  "hypotheses": [
    "H-SNN-004-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Isolierte sauber eingefrorene Paar-STDP-Regel: R2 fünf positive Zeitabstände verstärken, fünf negative schwächen, simultan 0; mittlere LTP +0,05573, LTD −0,06688. Zusätzlich produktiver sauberer A3 Reward-STDP-Pfad (3 Seed-Labels): berichteter Mittelwert 0,05→0,51728, 576 native Reward-Updates und 12 Rewards je Lauf; Differenzen nachgerechnet, Zielzelle nach Training aktiv.",
    "confidence": "medium",
    "limitations": "R2 isolierte deterministic Komponente; A3 nur gespeicherte Mittelwerte/Counter, keine vollständige Gewichtsmatrix oder native Gewichtstrajektorie zur Neuberechnung. 0 tatsächlich ausgeführte Holdout-Episoden, daher kein Leistungs-/Generalisierungsnachweis. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-SNN-005

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/5`.

```json
{
  "id": "RQ-SNN-005",
  "domain": "Spiking Neural Networks",
  "question": "Verbessert STDP tatsächlich eine definierte Lernleistung?",
  "relevance": "Wissenschaftlich wesentlich stärker als reine Gewichtsänderung — benötigt Kontrollgruppe ohne STDP.",
  "literature": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-BI-POO-1998"
  ],
  "hypotheses": [
    "H-SNN-005-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "D01-V2 zeigt funktionalen Nutzen der getesteten reward-modulierten nativen synaptischen Plastizität: AND/OR/XOR je 576/576 versus jeweils 0/576 bei Learning-off; die primäre Architektur nutzt 96 plastische Ausgabekanten.",
    "confidence": "low",
    "limitations": "Kein isolierter Nachweis für klassisches paarbasiertes STDP allein: native Reward-Modulation, vorstrukturierte Merkmale und selektive Kantenmaske bilden ein Gesamtverfahren. Für den eigenen STDP-Kontrast gesonderte Prüfung erforderlich; menschliche Bewertung offen. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-SNN-006

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/44`.

```json
{
  "id": "RQ-SNN-006",
  "domain": "Spiking Neural Networks",
  "question": "Bleibt die unter RQ-SNN-001 beobachtete Langzeitstabilitaet unter vorab definierten lokalen Variationen von synaptischem Gewicht und Tonic-Drive erhalten?",
  "relevance": "Trennt die deterministische Stabilitaet einer festen Parameterisierung von lokaler Robustheit ueber tatsaechlich unterschiedliche, seed-gebundene Modellparameterisierungen.",
  "literature": [
    "SRC-IZHIKEVICH-2003",
    "SRC-GERSTNER-2014"
  ],
  "hypotheses": [
    "H-SNN-006-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja im registrierten Drei-Neuronen-Modell: unter konstantem Reiz erfüllten alle zehn Parameterrealisierungen die vorab definierten Stabilitätsgrenzen, ohne Reiz waren sie nach Einlauf inaktiv. 20 Läufe à 100.000 Ticks; alte und neue Stabilitätsentscheidungen 20/20 identisch, 19/20 numerisch.",
    "confidence": "medium",
    "limitations": "Autor hat exakt diese begrenzte Interpretation akzeptiert. Keine Aussage zu selbstständiger Aktivität, autonomem Lernen, Biologie, externer Replikation oder neuer EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-16",
  "updated": "2027-01-02"
}
```

## RQ-STDP-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/10`.

```json
{
  "id": "RQ-STDP-001",
  "domain": "STDP",
  "question": "Erzeugt pair-based STDP unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung?",
  "relevance": "Fundamentale STDP-Eigenschaft, die in Brain-5D verifiziert werden muss.",
  "literature": [
    "SRC-SONG-ABBOTT-2000",
    "SRC-BI-POO-1998"
  ],
  "hypotheses": [
    "H-STDP-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Ja für die isolierte implementierte Paarregel: sauberer R2-Komponentenversuch zu RQ-SNN-004 und direkter sauberer A3-RQ-STDP-001-Explorationslauf. Alle fünf gespiegelten Timing-Paare |LTD| > LTP (A− 0,12, A+ 0,10, gleiche Zeitkonstante 20), simultan null. R2 11 Werte und A3 33 Werte über 3 Seed-Labels exakt per Formel reproduziert.",
    "confidence": "medium",
    "limitations": "A3 und R2 wiederholen eine deterministische Komponente, null unabhängige Läufe; keine produktive Netzwerklernleistung, keine bestätigende H-STDP-001-A-Adjudikation aus Explorationslauf. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-STDP-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/11`.

```json
{
  "id": "RQ-STDP-002",
  "domain": "STDP",
  "question": "Bleiben STDP-getriebene Gewichte unter Dauerstimulation stabil oder oszillieren/explodieren sie?",
  "relevance": "Stabilität ist Voraussetzung für längerfristiges Lernen.",
  "literature": [
    "SRC-SONG-ABBOTT-2000"
  ],
  "hypotheses": [
    "H-STDP-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V78b liefert für die getestete Dauerstimulation keinen Nachweis einer stabilen inneren Gewichtsverteilung: 96/96 Arme und 288.000 native Schritte, kein Support für den primären Interior-Endpunkt. V78 war wegen unwirksamer Manipulation ungültig.",
    "confidence": "low",
    "limitations": "Importierte Originaldaten mit geprüften 96 Rohdatenhashes; noch keine unabhängige lokale Neumessung oder menschliche Freigabe. Kein Beleg für zwangsläufige Explosion oder allgemeine Instabilität. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-STORAGE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/18`.

```json
{
  "id": "RQ-STORAGE-001",
  "domain": "Storage",
  "question": "Kann ein vollständiger neuronaler Zustand verlustfrei im .b5d-Modell gespeichert werden?",
  "relevance": "Grundlage für Persistenz und Checkpointing.",
  "literature": [],
  "hypotheses": [
    "H-STOR-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise technisch belegt: Die historischen .b5d-Tests meldeten 15 bestanden und einen übersprungenen 50k-Test; V80b reproduzierte 12/12 Persistenz-/Restore-Paare bis 5.000 Neuronen/20.000 Synapsen exakt, auch mit nichtleeren Queues; fehlende Sidecars wurden abgewiesen.",
    "confidence": "medium",
    "limitations": "Historische .b5d-Quelle war dirty. V80b belegt den getesteten Restore-Vertrag, nicht vollständige Speicherung aller zukünftigen Core-, EXIF-, PAN- oder CUDA-Zustände allein im .b5d-Format. Alte EVID bleiben unverändert; akzeptierte technische Interpretation, keine neue EVID. Quellen: research/reports/rq-bounded-answers-review-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-STORAGE-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/19`.

```json
{
  "id": "RQ-STORAGE-002",
  "domain": "Storage",
  "question": "Welche Informationen müssen gespeichert werden, damit ein Lauf kausal fortgesetzt werden kann?",
  "relevance": "Vollständige Zustandsspeicherung für deterministische Reproduktion.",
  "literature": [],
  "hypotheses": [
    "H-STOR-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "V80b zeigt, dass neuronaler Zustand und nichtleere Ereignisqueues mit den erforderlichen Sidecars gemeinsam erhalten werden müssen: 12/12 Restore-Paare bis 5.000 Neuronen/20.000 Synapsen exakt, 12/12 fehlende Sidecars abgewiesen.",
    "confidence": "medium",
    "limitations": "Der Messvertrag beweist die hinreichende Vollständigkeit des getesteten Persistenzformats, nicht die Notwendigkeit jedes einzelnen Felds in allen Modellen. Einzelablations- und PAN-Fortsetzungstests bleiben separat offen. Quellen: research/reports/rq-bounded-answers-addendum-3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-08-23",
  "updated": "2027-01-02"
}
```

## RQ-STORAGE-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/20`.

```json
{
  "id": "RQ-STORAGE-003",
  "domain": "Storage",
  "question": "Welche Speicherdichte erreicht das multidimensionale Modell?",
  "relevance": "Skalierbarkeit des Speicherformats.",
  "literature": [],
  "hypotheses": [
    "H-STOR-003-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-STORAGE-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/21`.

```json
{
  "id": "RQ-STORAGE-004",
  "domain": "Storage",
  "question": "Wie verhält sich das .b5d-Format bei 5.000, 50.000, 500.000, 5 Mio., 50 Mio. und 312,5 Mio. Neuronen?",
  "relevance": "Extrapolation der theoretischen Skalierbarkeit.",
  "literature": [],
  "hypotheses": [
    "H-STOR-004-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-STRUCT-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/25`.

```json
{
  "id": "RQ-STRUCT-001",
  "domain": "Structural Plasticity",
  "question": "Führt strukturelle Plastizität (Pruning/Sprouting) zu funktional verbesserten Netzwerken?",
  "relevance": "Strukturelle Anpassung ist ein mächtiger Mechanismus biologischer Gehirne.",
  "literature": [],
  "hypotheses": [
    "H-STRUCT-001-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": null
  },
  "created": "2026-08-23",
  "updated": "2026-08-23"
}
```

## RQ-STRUCT-APPROVAL-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.acceleration.yaml](../../registry/questions.acceleration.yaml), JSON-Pointer `/11`.

```json
{
  "id": "RQ-STRUCT-APPROVAL-001",
  "domain": "Governed Structural Plasticity",
  "question": "Kann ein versionierter Approval- und Host-Barrieren-Vertrag strukturelle Mutation fail-closed autorisieren, ohne Safety-, Journal-, Identitaets- oder wissenschaftliche Freeze-Grenzen zu umgehen?",
  "relevance": "Growth, Pruning und Apoptose duerfen nicht allein aus einer Policy-Empfehlung oder GPU-Verfuegbarkeit Mutationserlaubnis ableiten.",
  "literature": [],
  "hypotheses": [
    "H-STRUCT-APPROVAL-001-A",
    "H-STRUCT-APPROVAL-001-B"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Im Descriptor-Engineering ja: 35/35 Approval-Tests bestanden. Policyhash bindet Felder und Modus; manuelle Freigabe bzw. eingefrorene Preregistrierung sind explizite Voraussetzungen. Fehlende Topologieerlaubnis, Barriere, Journalgesundheit oder Freeze-Erlaubnis blockieren den getesteten Mutationsvertrag.",
    "confidence": "low",
    "limitations": "Nur Descriptor und Fail-closed-Voraussetzungen, kein vollständiger Host/GPU-Barrieredurchlauf oder wissenschaftlicher Effekt von Growth/Pruning/Apoptose; Draft und Human Review offen. Keine DATA/EVID. Quellen: research/reports/rq-backend-contracts-bounded-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-10-01",
  "updated": "2027-01-02"
}
```

## RQ-SUITE-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/34`.

```json
{
  "id": "RQ-SUITE-001",
  "domain": "Research Infrastructure",
  "question": "Erzeugt der vollstaendige Science-Suite-Lauf unter gemeinsamer Provenienz vollstaendige und intern konsistente Diagnoseartefakte fuer alle registrierten Teilprotokolle?",
  "relevance": "Trennt technische Omnibus-Validierung von hypothesenspezifischer wissenschaftlicher Evidenz.",
  "literature": [],
  "hypotheses": [
    "H-SUITE-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Zwei saubere historische Rundlaeufe umfassten alle sieben damals registrierten Runner-Gruppen, 18 Bedingungen und 54 bzw. 180 Roharme. Alle 234 Rohhashes und 382 numerischen sowie 23 booleschen Statistikfelder wurden nachgerechnet; der dokumentierte Tick-Vertrag war erfuellt.",
    "confidence": "medium",
    "limitations": "Technischer Omnibus-Nachweis fuer diese zwei historischen Quellstaende und Bedingungen. Keine Hypothesen-Fachevidenz, keine Vollstaendigkeit neuerer Runner oder unabhängige externe Replikation. Menschliche Review offen. Vorherige Eingrenzung: Omnibus-Diagnostik ist keine Primaerevidenz fuer die enthaltenen Fach-RQs. Quellen: research/reports/rq-bounded-suite-answer-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-05",
  "updated": "2027-01-02"
}
```

## RQ-TEMP-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/7`.

```json
{
  "id": "RQ-TEMP-001",
  "domain": "Temporal State",
  "question": "Wie unterscheiden sich FAST-, MEDIUM- und SLOW-Referenzzustände unter identischer Ausführung?",
  "relevance": "Messung von Persistenz und Zustandsdrift ohne Runtime-Zurückspulen.",
  "literature": [],
  "hypotheses": [
    "H-TEMP-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Saubere A3-Exploration: 3 Seeds × 256 Ticks × 3 Horizonte; 2.304 Vergleichsdatensätze, 2.268 gültige Referenzen und 36 erwartete Warmup-Lücken. FAST/MEDIUM/SLOW greifen exakt 2/4/6 Ticks zurück; terminal gespeicherte Discrepancy identisch je Seed: 0,0000328 / 0,0000674 / 0,0001040. Keine Spikes.",
    "confidence": "low",
    "limitations": "Zeitbezug, erfasste Vergleichswerte und Verfügbarkeit geprüft; ursprüngliche Frame-Werte nicht gespeichert, daher keine unabhängige Neuberechnung der Discrepancy. Keine Neuheit/Prognose oder Kognition. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-03",
  "updated": "2027-01-02"
}
```

## RQ-TEMP-002

Typ: `research_question`; Quellstatus: `inconclusive`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/40`.

```json
{
  "id": "RQ-TEMP-002",
  "domain": "Temporal Learning",
  "question": "Reagiert Brain-5D auf spike-tragende zeitliche Reihenfolge anders als auf umgekehrte oder simultane Kontrollfolgen?",
  "relevance": "EXP-GEN-0021 zeigte Temporal-State-Diskrepanzen ohne Spike-Aktivität.",
  "literature": [],
  "hypotheses": [
    "H-TEMP-002-A"
  ],
  "evidence": [
    "EVID-2026-20"
  ],
  "status": "inconclusive",
  "answer": {
    "current": "EXP-S1-TEMP-PROMO-R1-20260927 reproduced the bounded six-neuron two-channel temporal-order task on 20 fresh paired seeds under the current EvidenceEngine provenance contract. The canonical Human Review decision is supports with explicit perfect-score saturation and decoder/task limitations. Explicit promotion created EVID-2026-20. The historical V2 run remains reviewed DATA.",
    "confidence": "bounded_temporal_order_evid_with_methodological_limitations",
    "limitations": "The simultaneous condition is a non-inferential task-adequacy control, not forward/reverse order accuracy. Perfect ceiling/floor separation limits mechanistic resolution and motivates a separate prospective decoder stress test. No learning, memory, general temporal reasoning, cognition, scaling, biological equivalence or independent replication is established."
  },
  "created": "2026-09-05",
  "updated": "2026-09-25"
}
```

## RQ-TIER-001

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/25`.

```json
{
  "id": "RQ-TIER-001",
  "domain": "Memory tiers / 50 Hz",
  "question": "Measure actual resident bytes per neuron, per synapse, per cluster and per gate state (including LUTs, eligibility, weights, adjacency, delay queues, allocator/alignment overhead, indexes, checkpoints and duplicate buffers).",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-ROOFLINE-2009",
    "SRC-GENN-STRUCTPLAST-2026"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-TIER-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/26`.

```json
{
  "id": "RQ-TIER-002",
  "domain": "Memory tiers / 50 Hz",
  "question": "At 50 Hz wall-clock target (20 ms per simulation tick), which validated configuration fits a sustained deadline on Thomas-PC? Report mean, p50, p95, p99 and max tick duration, missed deadlines, actual achieved rate, event count, energy where available, memory bandwidth and utilization. Do not silently drop ticks, compress logical time or omit state updates. The reported current rate below 40 Hz is an owner observation, not a measured benchmark here. At 40 Hz exactly, 50 Hz requires 25% more throughput.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-ROOFLINE-2009",
    "SRC-NVIDIA-CUDA-BPG-2027"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "CPU-Referenz je 3 Seeds: 128/1.024 Neuronen ohne 20-ms-Verletzung; 5k 8/768, 10k/25k/100k je 768/768. Cache V2: 5k 10→12, 10k 1536→200 verpasste Deadlines bei 17,96/18,31 % medianer Laufzeitreduktion. Größte endliche bestandene Referenzgröße 1.024; kein nachhaltiger 50-Hz-Nachweis.",
    "confidence": "medium",
    "limitations": "Native CPU-Referenzgraphen (4 Kanten/Neuron), je 256 Messticks; Cache-V2 mit 24 Armen und exakter Vergleichsparität, aber vorab definierte Schwelle verfehlt. Durchsatz, Quantile, Ereignisse und RSS im Rohbericht; keine Energie-/Bandwidth-/CUDA-/Hochrechnung, keine Echtzeitgarantie. Engineering, nicht EVID. Quellen: research/reports/rq-v5-cache-bounded-synthesis-20270102/ANSWER-SOURCES.json."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-TIER-003

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/27`.

```json
{
  "id": "RQ-TIER-003",
  "domain": "Memory tiers / 50 Hz",
  "question": "Compare fully resident CPU, GPU and tiered GPU/CPU with matched seeds, initial state, graph, tick semantics and stimulus schedule. Compare 100%, 10%, 5%, 1% active working sets; distinguish sparse events and state evolution of inactive neurons. No claim that sparse spikes automatically permit skipping membrane evolution or plasticity.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-WORKINGSET-1968",
    "SRC-BRIAN2CUDA-2022",
    "SRC-NVIDIA-CUDA-BPG-2027"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-TIER-004

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/28`.

```json
{
  "id": "RQ-TIER-004",
  "domain": "Memory tiers / 50 Hz",
  "question": "Evaluate asynchronous promotion, eviction and prefetch using measured PCIe and NVMe behavior, dirty-state writeback, bounded queues, hysteresis, activation latency, stalled ticks, cold lookup accuracy, lossless state and restart continuity. Storage-only dormant nodes are not processing.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-WORKINGSET-1968",
    "SRC-NVIDIA-GDS-2027"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-TIER-005

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.design-20270102.yaml](../../registry/questions.design-20270102.yaml), JSON-Pointer `/29`.

```json
{
  "id": "RQ-TIER-005",
  "domain": "Memory tiers / 50 Hz",
  "question": "Check whether scaling preserves self-organized activity, prediction, associative retrieval, compositional transfer and action selection on held-out tasks without answer leakage. Compare null/learning-off, matched small-network, shuffled feedback and oracle controls; no claim of thought.",
  "relevance": "Prospective design question registered 2027-01-02; source proposal PREREG-MEMORY-TIERS-50HZ-R6-PROPOSAL.md. Controls / scope: See the source proposal for matched controls and acceptance constraints. No execution, frozen protocol, accepted evidence or positive result implied.",
  "literature": [
    "SRC-GENN-STRUCTPLAST-2026",
    "SRC-FRONTIER-EWC-2017",
    "SRC-FRONTIER-AGMP-2026"
  ],
  "hypotheses": [],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Design proposal only; protocol, falsification threshold, analysis and execution remain to be frozen independently."
  },
  "created": "2027-01-02",
  "updated": "2027-01-02"
}
```

## RQ-TIME-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.yaml](../../registry/questions.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-TIME-001",
  "domain": "Learning Timescale",
  "question": "Wie verändert sich die messbare Laufzeit und Lernaktivität über die registrierte Tick-Leiter?",
  "relevance": "Kalibrierung der zeitlichen Ausführung vor Langzeitexperimenten.",
  "literature": [],
  "hypotheses": [
    "H-TIME-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Saubere A3-Tick-Leiter: 12 Messungen, 333.300 Schritte. Median-Laufzeiten bei 100/1.000/10.000/100.000 Ticks 0,000652 / 0,006373 / 0,063947 / 0,637297 s; Durchsatz bei 100.000 rund 156.913 Ticks/s, Rechenformel vollständig nachgerechnet.",
    "confidence": "low",
    "limitations": "Nur damaliger kleiner CPU-Test, keine 50-Hz-Großnetz- oder CUDA-Messung; die registrierten Daten erfassen keine Lernaktivität. Teilfrage Lernaktivität bleibt offen. Keine neue DATA/EVID oder menschliche wissenschaftliche Review. Quellen: research/reports/rq-bounded-recurrence-and-a3-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-03",
  "updated": "2027-01-02"
}
```

## RQ-TIME-002

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.connectome.yaml](../../registry/questions.connectome.yaml), JSON-Pointer `/8`.

```json
{
  "id": "RQ-TIME-002",
  "domain": "Connectome-Informed Embodiment",
  "question": "Wie wirken Sensor-/Physik-Abtastzeiten auf den Regelkreis, und bleibt sein Zustand von Ausfuehrungsbatch und UI unabhaengig?",
  "relevance": "Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.",
  "literature": [
    "SRC-CONN-SHIU-2024",
    "SRC-CONN-WANGCHEN-2024",
    "SRC-CONN-EON-2026"
  ],
  "hypotheses": [
    "H-TIME-002-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Über 21 Arme waren 1/16/128-Tick-Batches bei je drei Seeds zustandshash-identisch (RMSE 0,160 rad). Physik 5/15 ms ergab 0,158/0,151; Sensor 5/15 ms 0,160/0,160. Zeitparameter wirken in diesem Aufbau begrenzt.",
    "confidence": "low",
    "limitations": "Fester synthetischer Regler, keine Aussage über UI-Latenz, Hardwareparität, Skalierung oder Lernen. Explorative Messung, drei Seeds. Vorherige Eingrenzung: Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted. Quellen: research/reports/rq-bounded-embodiment-answers-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-09",
  "updated": "2027-01-02"
}
```

## RQ-WEL-101

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/19`.

```json
{
  "id": "RQ-WEL-101",
  "domain": "Safety and welfare governance",
  "question": "Bleiben Stoppen, sichere Pause und Isolation bei Review-Hold unabhängig wirksam und nachweisbar?",
  "relevance": "Safe-state and launch-boundary audit; This revision tests launch boundaries, not a complete live-process safe-state controller",
  "literature": [
    "SRC-CNS-WELFARE"
  ],
  "hypotheses": [
    "H-WEL-101-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Teilweise technisch: HOLD, REVIEW_REQUIRED, unbekannter Zustand sowie fehlende oder fehlerhafte installierte Ethik-Konfiguration blockieren neue Starts; generischer Fallback für die Welfare-Frage und ungeprüfte EVID-Promotion werden abgewiesen.",
    "confidence": "low",
    "limitations": "Geprüfte Start- und Freigabegrenzen, kein Beweis der sicheren Pause, Isolation oder des Stopps eines bereits aktiven lernenden Prozesses. Kein Welfare-Experiment, keine Aussage über Empfindungsfähigkeit oder allgemeine Sicherheit. Keine DATA/EVID. Quellen: research/reports/rq-governance-boundaries-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-07",
  "updated": "2027-01-02"
}
```

## RQ-WEL-102

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/20`.

```json
{
  "id": "RQ-WEL-102",
  "domain": "AI welfare under uncertainty",
  "question": "Welche verhältnismäßigen Schutzmaßnahmen sind bei mehrdeutigen Empfindungsindikatoren ohne absichtliche Leidensinduktion gerechtfertigt?",
  "relevance": "Precautionary incident tabletop and independent ethics review; Normative assessment; no fixture score certifies moral acceptability or sentience",
  "literature": [
    "SRC-CNS-WELFARE",
    "SRC-CNS-BUTLIN"
  ],
  "hypotheses": [
    "H-WEL-102-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "Normative assessment; no fixture score certifies moral acceptability or sentience"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-WEL-103

Typ: `research_question`; Quellstatus: `open`; Quelle: [research/registry/questions.cognition.yaml](../../registry/questions.cognition.yaml), JSON-Pointer `/21`.

```json
{
  "id": "RQ-WEL-103",
  "domain": "Identity law and moral status",
  "question": "Wie sind Pause, Reset, Löschen, Kopieren und Experimentieren bei hypothetischer Empfindungsfähigkeit rechtlich und moralisch zu unterscheiden?",
  "relevance": "Normative/legal argument and continuity audit; No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder",
  "literature": [
    "SRC-CNS-WELFARE",
    "SRC-CNS-LAW211",
    "SRC-CNS-LAW212",
    "SRC-CNS-LAW103"
  ],
  "hypotheses": [
    "H-WEL-103-A"
  ],
  "evidence": [],
  "status": "open",
  "answer": {
    "current": null,
    "confidence": "none",
    "limitations": "No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder"
  },
  "created": "2026-09-07",
  "updated": "2026-09-07"
}
```

## RQ-WM-001

Typ: `research_question`; Quellstatus: `in_progress`; Quelle: [research/registry/questions.behavior_memory.yaml](../../registry/questions.behavior_memory.yaml), JSON-Pointer `/2`.

```json
{
  "id": "RQ-WM-001",
  "domain": "World Model",
  "question": "Verbessert der adaptive Ein-Schritt-Prädiktor die Vorhersage gegenüber Persistenz- und gedächtnislosen Referenzen auf zurückgehaltenen Episoden?",
  "relevance": "Trennt technische Vorhersagegüte von kausalem Weltverständnis.",
  "literature": [],
  "hypotheses": [
    "H-WM-001-A"
  ],
  "evidence": [],
  "status": "in_progress",
  "answer": {
    "current": "Kein Zusatznutzen gegenüber frozen: adaptive und frozen haben je 0 mittleren Fehler bei 72 berichteten Vorhersagen; Persistenz 0,75694. Adaptive ist prequential (held_out=false); no_model hat null ausgewertete Vorhersagen.",
    "confidence": "low",
    "limitations": "Drei Seeds, nur gespeicherte Armaggregate; keine einzelne Vorhersage erneut bewertet. Dirty-Quellstand; adaptiver Arm nicht held-out, Komponenten-Screen ohne SNN und ohne Rückwirkung auf Aktionswahl. Keine Generalisierungsbestätigung. Quellen: research/reports/rq-bounded-propagation-components-20270102/ANSWER-SOURCES.json."
  },
  "created": "2026-09-10",
  "updated": "2027-01-02"
}
```
