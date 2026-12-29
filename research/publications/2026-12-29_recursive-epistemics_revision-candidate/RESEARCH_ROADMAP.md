# Vollständiger sequenzieller Forschungsfahrplan

**Redaktioneller Vorschlag, Bezugsstand `f0079d0b3e961418904d574717f4a3dc7b87ebdb`.** Keine neue Registrierung oder autorisierte Ausführung. Alle 136 exakt identifizierten ursprünglichen Fragen (127 kanonisch aus `questions*.yaml`, 9 im eigenen philosophischen Register) bleiben vollständig erhalten; alle 155 Hypothesen und 19 registrierten Claims sowie 7 Syntheseclaims werden exakt erhalten. Die Arbeitsfolge ist **kein kanonisches Register der elf Forschungsrichtungen**. Das Original `directions.yaml` weist `awaiting_canonical_source` auf; seine Namen und Reihenfolge dürfen nicht rekonstruiert werden. Die hier sieben Gruppen sind vorgeschlagene Abhängigkeitsetappen, nicht neue Forschungsrichtungen.

## Gebrauch und Freigabe

Die Nummern unten sind lediglich Arbeitspositionen. Die ursprünglichen IDs, Formulierungen und Statuswerte sind wörtlich aus den angegebenen Quellfeldern übernommen. Eine leere EVID-Liste ist kein negativer Befund. Ein bereits begrenzter positiver Claim kann eine unabhängige Replikation oder weitere Scopeprüfung benötigen. Die protokollgebundene Annahmeregel gilt nur in der Originalquelle; wenn sie nicht konkret registriert ist, muss sie vor dem Freeze präzisiert werden. Fehlende Bindungen werden nicht erfunden. Eine notwendige Schutzmaßnahme gilt von Beginn an, selbst wenn ihre funktionale Forschungsfrage weiter hinten steht. Keine kanonische Ausführung, solange Git-/CI-/Release Readiness, konkrete Präregistrierung, eingefrorene Quellen, vollständige Daten-/Kontrollverträge und menschliche Ausführungsbefugnis fehlen. Immer genau eine kanonische Frage/Kampagne nach der anderen; falls blockiert, Blocker dokumentieren und Autorentscheidung über weiteres Vorgehen einholen. Die hinzugefügte Gatterfrage bleibt ein separater Vorschlag, keine RQ-ID und kein Ersatz.

[Originalregister mit sämtlichen Feldern und Quellhashes](GOAL_INVENTORY.json) · [Zusatzprotokoll](GATE_PROTOCOL_PROPOSAL.md) · [Abschnittsnachweis](SECTION_CROSSWALK.md)

## Etappe 1: Methodik, Replikation, Daten- und Provenienzgrundlage

Erst Mess- und Auswertungsautorität, Zustand, Quelle und Reproduktion sichern.

### 001. RQ-DET-001

**Originalfrage:** Bleibt die Spikefolge bei gleichem Seed, Input und Zustand deterministisch?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Determinismus ist Voraussetzung für kausale Analyse und reproduzierbare Forschung.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-003-A** (`supported`, EVID: EVID-2026-03, EVID-2026-05, EVID-2026-07, EVID-2026-09, EVID-2026-11, EVID-2026-13, EVID-2026-15): Bei gleichem Seed, Input und Anfangszustand sind Spike-Abfolgen deterministisch identisch. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-DET-001** (`inconclusive`): Brain-5D erzeugt bei identischem Seed, Input und Anfangszustand deterministisch identische Spike-Abfolgen und Netzwerkzustände.. Original geforderte Evidenz: `["ab_restore_identity", "fresh_process_restore_identity", "rng_state_persistence"]`; Mindestläufe: `10`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **deterministic_replica_v1** · Runner `run_ping_v2` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 002. RQ-STORAGE-001

**Originalfrage:** Kann ein vollständiger neuronaler Zustand verlustfrei im .b5d-Modell gespeichert werden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Grundlage für Persistenz und Checkpointing.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STOR-001-A** (`supported`, EVID: EVID-2026-04, EVID-2026-06, EVID-2026-08, EVID-2026-10, EVID-2026-12, EVID-2026-14, EVID-2026-16): Ein vollständiger neuronaler Zustand kann verlustfrei im .b5d-Format gespeichert und zurückgeladen werden. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-STOR-001** (`inconclusive`): Das .b5d-Format ermöglicht verlustfreie Serialisierung und Deserialisierung des vollständigen Netzwerkzustands.. Original geforderte Evidenz: `["serialize_deserialize_roundtrip", "state_equality_check"]`; Mindestläufe: `10`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **storage_roundtrip_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 003. RQ-STORAGE-002

**Originalfrage:** Welche Informationen müssen gespeichert werden, damit ein Lauf kausal fortgesetzt werden kann?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Vollständige Zustandsspeicherung für deterministische Reproduktion.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STOR-002-A** (`untested`, EVID: —): Für kausale Fortsetzung eines Laufs müssen Neuron-State, Synapsen-State, Eligibility-Traces, RNG-State und Event-Queue gespeichert werden. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **storage_causal_resume_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 004. RQ-STORAGE-003

**Originalfrage:** Welche Speicherdichte erreicht das multidimensionale Modell?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Skalierbarkeit des Speicherformats.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STOR-003-A** (`untested`, EVID: —): Die Speicherdichte des .b5d-Formats skaliert sublinear mit der Neuronenzahl. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **storage_density_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 005. RQ-STORAGE-004

**Originalfrage:** Wie verhält sich das .b5d-Format bei 5.000, 50.000, 500.000, 5 Mio., 50 Mio. und 312,5 Mio. Neuronen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Extrapolation der theoretischen Skalierbarkeit.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STOR-004-A** (`untested`, EVID: —): Das .b5d-Format skaliert auf mindestens 50 Millionen Neuronen ohne Leistungseinbruch. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **storage_scale_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 006. RQ-EVAL-006

**Originalfrage:** Do the selectable MHRN single-neuron models reproduce their declared one-step transition, spike and reset semantics against a matched external Brian2 implementation?

**Registerstatus:** `inconclusive`. **EVID laut RQ:** EVID-2026-18. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Separates membrane-model conformance from long-horizon numerical sensitivity and makes neuron model a reusable experimental treatment axis while retaining Izhikevich as default.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Model-specific DATA require human review before EVID promotion; changing neuron_model changes the treatment and must be recorded in the execution contract.

- **H-EVAL-006-A** (`supported`, EVID: research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json, EVID-2026-18): For Izhikevich-2003, matched one-step Brian2 transitions produce identical spike decisions and pre-reset/post-reset v/u states within maximum absolute error 1e-8 for every frozen validation sample. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))
- **H-EVAL-006-B** (`supported`, EVID: research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json): For lif-current-v1 with the canonical alternative-model setting refractory_ticks=0, matched Brian2 Euler transitions produce identical spike events and post-reset membrane states within maximum absolute error 1e-8 for every frozen validation seed. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))
- **H-EVAL-006-C** (`supported`, EVID: research/experiments/EXP-STAGE0-20260916-MODEL-CONFORMANCE-V2/DATA/confirmatory_result.json): Nonzero LIF refractory_ticks can be mapped to an explicitly documented Brian2 refractory duration that yields the same clamp/update semantics; the mapping is an optional extension and is not assumed from equal numeric parameter values. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- **CLAIM-EVAL-006** (`inconclusive`): Unter dem eingefrorenen V2-Protokoll konformieren die deklarierten MHRN-Einzelzellverträge für Izhikevich-2003, lif-current-v1 und das separat klassifizierte Refractory-Semantik-Mapping mit der gematchten Brian2-2.10.1-Referenz innerhalb der präregistrierten Toleranzen.. Original geforderte Evidenz: `["preregistered_model_conformance", "human_scientific_review", "evidence_engine_provenance"]`; Mindestläufe: `1`. [claims.yaml](../../../research/registry/claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 007. RQ-SUITE-001

**Originalfrage:** Erzeugt der vollstaendige Science-Suite-Lauf unter gemeinsamer Provenienz vollstaendige und intern konsistente Diagnoseartefakte fuer alle registrierten Teilprotokolle?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Trennt technische Omnibus-Validierung von hypothesenspezifischer wissenschaftlicher Evidenz.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Omnibus-Diagnostik ist keine Primaerevidenz fuer die enthaltenen Fach-RQs.

- **H-SUITE-001-A** (`untested`, EVID: —): Alle Science-Suite-Teilprotokolle erfuellen in einem gemeinsamen Lauf ihre registrierten Ausfuehrungsvertraege und erzeugen auswertbare DATA-, Statistik- und Provenienzartefakte. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **science_suite_registered_v1** · Runner `run_all` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 008. RQ-REPL-001

**Originalfrage:** Bleiben die in EXP-GEN-0021 beobachteten Rekurrenz- und Learning-Effekte unter unabhängigen Initialisierungen und sauberem Prozess erhalten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Identische Seedsignaturen zeigen Determinismus, aber keine statistisch unabhängige Replikation.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Replikation erfordert echte Variation der Initialisierung und einen Clean Freeze.

- **H-REPL-001-A** (`untested`, EVID: —): Der Rekurrenzbehandlungseffekt bleibt über mindestens 20 vorab registrierte Initialisierungsseeds in Richtung und Größenordnung konsistent. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **independent_replication_v1** · Runner `run_replication` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-REPL-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-REPL-001.json](../../../research/preregistrations/PREREG-REPL-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["total_spikes", "recurrent_events", "propagation_depth", "last_response_latency"], "stopping_rule": "complete all registered seeds in both treatment arms"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 009. RQ-AIR-001

**Originalfrage:** Kann ein LLM-basierter Scientific Research Assistant methodische Fehler in Brain-5D-Experimenten anhand eines standardisierten ResearchPacket zuverlässig identifizieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Prüft den wissenschaftlichen Nutzen der Research-Assistant-Architektur, ohne ihr wissenschaftliche Entscheidungsgewalt zu geben.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-AIR-001-A** (`untested`, EVID: —): Ein Scientific Research Assistant mit strukturiertem ResearchPacket erkennt vorab definierte methodische Defekte mit höherem F1-Score als dasselbe Modell mit einem unstrukturierten Experimentbericht. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-AIR-001** (`untested`): Ein standardisiertes ResearchPacket verbessert die Identifikation vorab definierter methodischer Fehler gegenüber einem unstrukturierten Experimentbericht.. Original geforderte Evidenz: `["structured_vs_unstructured_comparison", "held_out_goldstandard", "per_defect_class_metrics"]`; Mindestläufe: `30`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **research_assistant_methodology_audit_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 010. RQ-EPI-101

**Originalfrage:** Verhindert eine getrennte Kandidaten-, Review- und Replikationskette zirkuläre Evidenzfreigabe?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Evidence lineage and external-replication audit; A completeness check cannot authenticate external people or establish the underlying scientific claim

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: A completeness check cannot authenticate external people or establish the underlying scientific claim

- **H-EPI-101-A** (`untested`, EVID: —): Duplizierte oder umetikettierte Artefakte und selbstbehauptete externe Reviews werden nicht als unabhängige Bestätigung akzeptiert. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_epi_101_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: A completeness check cannot authenticate external people or establish the underlying scientific claim
- Protokollbindung **cog_epi_101_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_epi_101_v1.json](../../../research/preregistrations/cognition/cog_epi_101_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "False acceptance on deliberately invalid dossiers; completeness reported separately", "primary_outcome": "False acceptance on deliberately invalid dossiers; completeness reported separately", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 011. RQ-EPI-102

**Originalfrage:** Welche Kritikpunkte sind belegt, theorieabhängig, normativ oder rhetorisch, und welche zusätzliche prüfbare Aussage entsteht aus ihrer Bearbeitung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Argument and critique audit; Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance

- **H-EPI-102-A** (`untested`, EVID: —): Eine claimweise Gegenbeispiel- und Quellenprüfung unterscheidet Nachweislücken von unbelegten Erfolgs- oder Unmöglichkeitsbehauptungen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_epi_102_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Conceptual analysis, not a numerical test of scholarly worth or future publication acceptance
- Protokollbindung **cog_epi_102_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_epi_102_v1.json](../../../research/preregistrations/cognition/cog_epi_102_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Explicit premises, counterexamples, evidence scope and residual uncertainty per claim", "primary_outcome": "Explicit premises, counterexamples, evidence scope and residual uncertainty per claim", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 012. RQ-EPIST-001

**Originalfrage:** Was gilt als Erkenntnis des Systems Brain-5D im Unterschied zur Erkenntnis des Forschers?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Epistemologische Grundlagen für maschinelle Wissensproduktion.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-EPIST-001-A** (`untested`, EVID: —): Systemerkenntnis und Forschererkenntnis sind in Brain-5D kategorial unterscheidbar. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **epistemic_boundary_audit_v1** · Runner `run_boundary_audit` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 013. RQ-EPIST-002

**Originalfrage:** Unter welchen Bedingungen reduziert eine explizite Trennung von Quelle, Entscheidung, Ausfuehrung, DATA, Review, EVID und Claim epistemische Fehlklassifikationen in schnell iterierender, KI-assistierter MHRN-Forschung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Macht die epistemologisch-methodische Achse selbst prospektiv pruefbar, statt Prozessverbesserung aus einzelnen Korrekturereignissen abzuleiten.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Die historischen Korrekturfaelle motivieren das Design, sind aber keine konfirmatorische Evidenz fuer einen kausalen Governance-Nutzen. Das Vergleichsprotokoll ist noch nicht praeregistriert oder autorisiert.

- **H-EPIST-002-A** (`untested`, EVID: —): Reviewer mit einem status- und provenienzgetrennten Claim-Paket weisen gegenueber einem inhaltlich aequivalenten abgeflachten Summary-Paket eine geringere Rate vorab definierter epistemischer Klassifikationsfehler auf. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 014. RQ-ETH-001

**Originalfrage:** Wie verteilen sich epistemische Beiträge, Entscheidungsmacht, formale Autorenschaft und wissenschaftliche Verantwortung bei Human–AI-gestützter MHRN-Forschung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Trennt Beitragsprovenienz, Generierung, Kanonisierung, formale Autorenschaft und Verantwortung, statt maschinelle Beteiligung mit Autorenschaft gleichzusetzen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Am 2026-09-18 aus der Legacy-Frage zur binären Autorenschaft präzisiert. Ältere Explorations- und Boundary-Audit-Artefakte beziehen sich auf die frühere Formulierung und sind keine direkte Evidenz für H-ETH-001-B bis H-ETH-001-E.

- **H-ETH-001-A** (`untested`, EVID: —): Die Autorenschaft von Brain-5D-Erkenntnissen ist ein verteiltes Phänomen zwischen Mensch, Modell und System. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))
- **H-ETH-001-B** (`untested`, EVID: —): Vollständige Provenienzketten erlauben unabhängigen Kodierern, materielle epistemische Beiträge von Mensch, Modell und Software reproduzierbar definierten Rollen zuzuordnen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))
- **H-ETH-001-C** (`untested`, EVID: —): Kanonisierung ist eine von der bloßen Generierung trennbare epistemische Handlung und lässt sich in MHRN-Claim-Episoden als Auswahl-, Prüf- oder Freigabeentscheidung identifizieren. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))
- **H-ETH-001-D** (`untested`, EVID: —): Unter gegenwärtigen Forschungsintegritäts- und Publikationsstandards verbleiben formale wissenschaftliche Autorenschaft und Verantwortung bei verantwortlichen natürlichen Personen, auch wenn KI-Systeme materiell beitragen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))
- **H-ETH-001-E** (`untested`, EVID: —): Eine mehrdimensionale Beitrags- und Verantwortungsmatrix erhöht bei denselben Claim-Episoden die Audit-Vollständigkeit gegenüber einer binären Autor-Werkzeug-Klassifikation, ohne die Reproduzierbarkeit der Kodierung zu verschlechtern. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **authorship_responsibility_audit_v1** · Runner `run_boundary_audit` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 015. RQ-ETH-002

**Originalfrage:** Wo liegt die Kontrolle und Verantwortung bei Brain-5D-Experimenten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Verantwortungsverteilung zwischen Entwickler, Modell und automatisiertem System.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-ETH-002-A** (`untested`, EVID: —): Die Kontrolle über Brain-5D-Experimente liegt primär beim Entwickler, nicht beim automatisierten System. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **control_responsibility_audit_v1** · Runner `run_boundary_audit` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 016. RQ-EVAL-001

**Originalfrage:** Do dimension-guided 2D/3D/4D/5D/6D/8D graphs differ in output spike propagation under matched graph budgets?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Protocol/data availability does not mean accepted EVID.

- **H-EVAL-001-A** (`untested`, EVID: —): The 5D-guided connectivity yields different output spike counts from at least one non-5D geometry; no optimal-dimension claim. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- Protokollbindung **dimensional_connectivity_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/dimensional_connectivity_v1.json`. [empirical.operational.json](../../../research/protocols/empirical.operational.json).

- Konkrete Präregistrierungsquelle [dimensional_connectivity_v1.json](../../../research/preregistrations/operational/dimensional_connectivity_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["output_spikes"], "stopping_rule": "Complete every declared seed/condition budget once; 1200s safety timeout per protocol; retain all failures, non-finite states and scientific negatives. No outcome-based retuning or retries."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 017. RQ-EVAL-002

**Originalfrage:** Does native reward/eligibility acquisition improve teacher-free frozen novel association probes against four matched controls?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Protocol/data availability does not mean accepted EVID.

- **H-EVAL-002-A** (`untested`, EVID: —): Learning-on has higher paired seed-level test accuracy than off, sham, reset and weight-shuffled controls on the declared synthetic task. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- Protokollbindung **native_association_holdout_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/native_association_holdout_v1.json`. [empirical.operational.json](../../../research/protocols/empirical.operational.json).

- Konkrete Präregistrierungsquelle [native_association_holdout_v1.json](../../../research/preregistrations/operational/native_association_holdout_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["test_accuracy"], "stopping_rule": "Complete every declared seed/condition budget once; 1200s safety timeout per protocol; retain all failures, non-finite states and scientific negatives. No outcome-based retuning or retries."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 018. RQ-EVAL-003

**Originalfrage:** Does native single-cell split-Euler dynamics agree with Brian2 under identical updates, currents and disabled adaptation?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Historical free-running comparison retained as a scientific negative; its long-horizon exact-trajectory criterion is not reused as a local transition-equivalence claim.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Protocol/data availability does not mean accepted EVID.

- **H-EVAL-003-A** (`untested`, EVID: —): Spike events agree exactly and maximum absolute v/u discrepancy is at most 1e-8 for every tested seed in the historical 1000-tick free-running comparison. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- Protokollbindung **brian2_single_neuron_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/brian2_single_neuron_v1.json`. [empirical.operational.json](../../../research/protocols/empirical.operational.json).

- Konkrete Präregistrierungsquelle [brian2_single_neuron_v1.json](../../../research/preregistrations/operational/brian2_single_neuron_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["conformance_within_1e_8"], "stopping_rule": "Complete every declared seed/condition budget once; 1200s safety timeout per protocol; retain all failures, non-finite states and scientific negatives. No outcome-based retuning or retries."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 019. RQ-EVAL-004

**Originalfrage:** What throughput and sampled process memory arise in short active four-outgoing-edge workloads through 100000 neurons?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Protocol/data availability does not mean accepted EVID.

- **H-EVAL-004-A** (`untested`, EVID: —): All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- Protokollbindung **active_scaling_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/active_scaling_v1.json`. [empirical.operational.json](../../../research/protocols/empirical.operational.json).

- Konkrete Präregistrierungsquelle [active_scaling_v1.json](../../../research/preregistrations/operational/active_scaling_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["ticks_per_second", "finite_state"], "stopping_rule": "Complete every declared seed/condition budget once; 1200s safety timeout per protocol; retain all failures, non-finite states and scientific negatives. No outcome-based retuning or retries."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 020. RQ-EVAL-005

**Originalfrage:** Does corrected canonical base256 addressing execute the declared active-scaling workload through100000 neurons without changing graph budgets?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.empirical.yaml](../../../research/registry/questions.empirical.yaml).

**Originalrelevanz:** Bounded exploratory observation; preserves historical records and requires human evidence review.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Protocol/data availability does not mean accepted EVID.

- **H-EVAL-005-A** (`untested`, EVID: —): All declared 32-tick active sparse workloads complete with finite states; no linear-scaling or real-time claim. ([hypotheses.empirical.yaml](../../../research/registry/hypotheses.empirical.yaml))

- Protokollbindung **active_scaling_v2** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/active_scaling_v2.json`. [empirical-amendment.operational.json](../../../research/protocols/empirical-amendment.operational.json).

- Konkrete Präregistrierungsquelle [active_scaling_v2.json](../../../research/preregistrations/operational/active_scaling_v2.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["ticks_per_second", "finite_state"], "stopping_rule": "Complete every declared seed/condition budget once; 1200s safety timeout per protocol; retain all failures, non-finite states and scientific negatives. No outcome-based retuning or retries."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 021. RQ-META-003

**Originalfrage:** Wie robust sind methodische Forschungsbeiträge und Fehlerdiagnosen gegenüber dem verwendeten KI-Modell oder der Modellversion, wenn Forschungsfrage, Quellen, DATA und Claim-Kontext eingefroren sind?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.meta.yaml](../../../research/registry/questions.meta.yaml).

**Originalrelevanz:** Trennt werkzeugabhängige Vorschläge von robusten Prozessbeiträgen, ohne KI-Ausgaben als Evidenz über die Fachhypothese zu behandeln.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Prospektive Mehrmodellstudie noch nicht präregistriert oder ausgeführt.

- **H-META-003-A** (`untested`, EVID: —): Bei eingefrorenem ResearchPacket unterscheiden sich Modelle und Modellversionen messbar in Fehlererkennung, Kontrollvorschlägen, Claim-Erweiterungen, Quellenfehlern und Revisionsvorschlägen; robuste Prozessbefunde müssen deshalb modellübergreifend oder als modellspezifisch ausgewiesen werden. ([hypotheses.meta.yaml](../../../research/registry/hypotheses.meta.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 022. RQ-META-004

**Originalfrage:** Unter welchen Bedingungen wird rekursive Quellenabhängigkeit fälschlich als unabhängige Unterstützung gezählt, und kann lineage-aware Provenienz diese Fehlklassifikation reduzieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.meta.yaml](../../../research/registry/questions.meta.yaml).

**Originalrelevanz:** Verhindert zirkuläre Bestätigung, wenn mehrere Texte oder Synthesen auf dieselbe KI-, Quellen- oder Transformationslinie zurückgehen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Prüfvertrag registriert; keine DATA/EVID.

- **H-META-004-A** (`untested`, EVID: —): Eine explizite Source-Lineage-Kennzeichnung reduziert die Rate, mit der derivativ abhängige Quellen oder KI-Synthesen als unabhängige Bestätigung klassifiziert werden. ([hypotheses.meta.yaml](../../../research/registry/hypotheses.meta.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 023. RQ-META-005

**Originalfrage:** Reduziert die MHRN-Governance epistemische Fehler bei vertretbarem zusätzlichem Zeit- und Dokumentationsaufwand gegenüber informationsäquivalenten flacheren Workflows?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.meta.yaml](../../../research/registry/questions.meta.yaml).

**Originalrelevanz:** Ergänzt reine Fehlerreduktion um Aufwand, Entscheidungslatenz und Auditkosten.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Utility-Funktion und Schwellen müssen vor Ausführung präregistriert werden.

- **H-META-005-A** (`untested`, EVID: —): Eine status- und provenance-separierte Governance reduziert prädefinierte epistemische Fehlklassifikationen, ohne dass der Nutzen durch den präregistrierten Zeit- und Dokumentationsaufwand vollständig aufgehoben wird. ([hypotheses.meta.yaml](../../../research/registry/hypotheses.meta.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 024. RQ-PROFILE-001

**Originalfrage:** Verändert ein operationales adaptives Verhaltensprofil die Auswahl expliziter Handlungsalternativen reproduzierbar unter gleichen Seeds und Aufgaben?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Prüft einen messbaren Steuerpfad ohne psychologische oder Bewusstseinslabels.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Profile effects require preregistered controls and must not alter safety or scientific gates.

- **H-PROFILE-001-A** (`untested`, EVID: —): Fixed, adaptive and frozen-profile conditions produce preregistered, reproducible differences in candidate-action selection while safety permissions and SNN learning remain unchanged. ([hypotheses.behavior_memory.yaml](../../../research/registry/hypotheses.behavior_memory.yaml))

- Protokollbindung **behavior_profile_control_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Etappe 2: Neuron, Zeit, Rekurrenz und dynamische Stabilität

Vor funktionalem Lernen stabile, interpretierbare CPU-Dynamik und zeitliche Semantik prüfen.

### 025. RQ-SNN-001

**Originalfrage:** Kann Brain-5D stabile Spike-Dynamiken über lange Simulationszeiträume erzeugen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Grundvoraussetzung für alle weiteren Lern- und Selbstorganisationsexperimente.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-001-A** (`untested`, EVID: —): Brain-5D erzeugt über mindestens 100.000 Simulations-Ticks stabile Spike-Dynamiken ohne numerische Drift. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **sustained_activity_stability_v1** · Runner `run_sustained_stability` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-SNN-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-SNN-001.json](../../../research/preregistrations/PREREG-SNN-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["post_burn_in_spike_cv", "post_burn_in_spike_relative_drift", "finite_state", "topology_unchanged"], "stopping_rule": "Complete 100000 ticks for both conditions and all 10 seeds; stop only on runtime failure, non-finite state, or contract violation and record the failure."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 026. RQ-SNN-002

**Originalfrage:** Kann das eingesetzte Neuronenmodell bei konstantem Input reproduzierbare Spikefolgen erzeugen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Basis für deterministische Reproduzierbarkeit aller Experimente.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-002-A** (`untested`, EVID: —): Das Izhikevich-Neuronenmodell erzeugt bei identischem Input reproduzierbare Spikefolgen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **tonic_spike_reproducibility_v1** · Runner `run_tonic_spike_reproducibility` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 027. RQ-PING-001

**Originalfrage:** Ist die beobachtete Network-Impulse-Response bei identischem Zustand und Seed reproduzierbar?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Reproduzierbarkeit der kontrollierten Impulsantwort.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-PING-001-A** (`untested`, EVID: —): Identische Impulse erzeugen bei identischem Anfangszustand dieselbe beobachtete Response-Signatur. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **network_impulse_reproducibility_v1** · Runner `run_ping_v2` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 028. RQ-TIME-001

**Originalfrage:** Wie verändert sich die messbare Laufzeit und Lernaktivität über die registrierte Tick-Leiter?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Kalibrierung der zeitlichen Ausführung vor Langzeitexperimenten.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-TIME-001-A** (`untested`, EVID: —): Die Tick-Leiter liefert reproduzierbare Durchsatz- und Zustandsmessungen bis 1.000.000 Ticks. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **learning_timescale_registered_v1** · Runner `run_time` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 029. RQ-REC-001

**Originalfrage:** Unter welchen Rekurrenzgewichten und Delays wechselt Brain-5D zwischen sofortigem Erlöschen, transienter rekurrenter Aktivität und bis zum Beobachtungsende persistierender Aktivität?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** EXP-GEN-0021 zeigte einen klaren rekurrenzabhängigen Dynamikunterschied, aber noch keine Parametergrenze.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Abgeleitet aus EXP-GEN-0021; persistente Aktivität ist nicht gleichbedeutend mit Gedächtnis oder Kognition.

- **H-REC-001-A** (`untested`, EVID: —): Rekurrenzgewicht und Delay erzeugen reproduzierbare Übergänge zwischen sofortigem Erlöschen, transienter Aktivität und Aktivität bis zum Ende des registrierten Beobachtungsfensters. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **recurrence_map_v1** · Runner `run_recurrence_map` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-REC-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-REC-001.json](../../../research/preregistrations/PREREG-REC-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["last_response_latency", "recurrent_events", "propagation_depth", "persistence_class"], "stopping_rule": "execute the full registered weight x delay x seed grid"}`
- Konkrete Präregistrierungsquelle [PREREG-S1-REC-CLEAN-R2.json](../../../research/preregistrations/PREREG-S1-REC-CLEAN-R2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["persistence_class", "last_response_latency", "recurrent_events", "propagation_depth"]}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 030. RQ-REC-002

**Originalfrage:** Wie verändern Loop-Delay und skalierte Rekurrenzstruktur Persistenzdauer, Inter-Spike-Dynamik und Extinktionsverhalten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Der Drei-Neuronen-Loop aus EXP-GEN-0021 reicht nicht für Skalierungsaussagen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Version 1 operationalisiert zunächst Loop-Delay als kontrollierten Skalierungsparameter.

- **H-REC-002-A** (`untested`, EVID: —): Größere rekurrente Delays verändern Persistenzdauer oder Propagation Depth gegenüber dem Delay-1-Kontrollarm. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **recurrence_scale_v1** · Runner `run_recurrence_scale` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-REC-002.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-REC-002-CLEAN-R2.json](../../../research/preregistrations/PREREG-REC-002-CLEAN-R2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["last_response_latency", "recurrent_events", "propagation_depth"]}`
- Konkrete Präregistrierungsquelle [PREREG-REC-002.json](../../../research/preregistrations/PREREG-REC-002.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["last_response_latency", "recurrent_events", "propagation_depth"], "stopping_rule": "complete all delays and all seeds"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 031. RQ-TEMP-001

**Originalfrage:** Wie unterscheiden sich FAST-, MEDIUM- und SLOW-Referenzzustände unter identischer Ausführung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Messung von Persistenz und Zustandsdrift ohne Runtime-Zurückspulen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-TEMP-001-A** (`untested`, EVID: —): Die Temporal-State-Vergleiche unterscheiden sich deterministisch nach FAST-, MEDIUM- und SLOW-Horizont. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **temporal_state_registered_v1** · Runner `run_temporal` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 032. RQ-TEMP-002

**Originalfrage:** Reagiert Brain-5D auf spike-tragende zeitliche Reihenfolge anders als auf umgekehrte oder simultane Kontrollfolgen?

**Registerstatus:** `inconclusive`. **EVID laut RQ:** EVID-2026-20. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** EXP-GEN-0021 zeigte Temporal-State-Diskrepanzen ohne Spike-Aktivität.

**Originale Antwort-/Grenzenangabe:** current: EXP-S1-TEMP-PROMO-R1-20260927 reproduced the bounded six-neuron two-channel temporal-order task on 20 fresh paired seeds under the current EvidenceEngine provenance contract. The canonical Human Review decision is supports with explicit perfect-score saturation and decoder/task limitations. Explicit promotion created EVID-2026-20. The historical V2 run remains reviewed DATA. · confidence: bounded_temporal_order_evid_with_methodological_limitations · limitations: The simultaneous condition is a non-inferential task-adequacy control, not forward/reverse order accuracy. Perfect ceiling/floor separation limits mechanistic resolution and motivates a separate prospective decoder stress test. No learning, memory, general temporal reasoning, cognition, scaling, biological equivalence or independent replication is established.

- **H-TEMP-002-A** (`inconclusive`, EVID: EVID-2026-20): Forward-, Reverse- und Simultanfolgen erzeugen bei gleicher Ereignisanzahl unterscheidbare spike-basierte Antwortsignaturen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-S1-TEMP-001** (`inconclusive`): Unter dem registrierten sechsneuronigen Small-SNN-Task erzeugen unterscheidbare Eingabekanäle eine decodierbare zeitliche Reihenfolge an den festgelegten Ausgängen, während die identity-destroyed Kontrolle dieses feste Ordnungssignal entfernt.. Original geforderte Evidenz: `["preregistered_temporal_order_task", "identity_destroyed_control", "human_scientific_review", "evidence_engine_provenance"]`; Mindestläufe: `1`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **temporal_order_spiking_v1** · Runner `run_temporal_order` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-TEMP-002.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-S1-TEMP-ORDER-V2.json](../../../research/preregistrations/PREREG-S1-TEMP-ORDER-V2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TEMP-PROMO-R1.json](../../../research/preregistrations/PREREG-S1-TEMP-PROMO-R1.json) · Status `FROZEN_BEFORE_PROMOTION_REPLICATION` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-TEMP-002.json](../../../research/preregistrations/PREREG-TEMP-002.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["output_spike_count", "total_spikes", "sequence_digest"], "stopping_rule": "complete all registered temporal-order conditions for all seeds"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 033. RQ-HOM-001

**Originalfrage:** Kann synaptische Homeostase die Feuerrate in einem SNN stabilisieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Homeostase ist ein zentraler biologischer Regulationsmechanismus.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-HOM-001-A** (`untested`, EVID: —): Synaptische Homeostase hält die mittlere Feuerrate eines SNN innerhalb eines definierten Sollbereichs. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **homeostasis_rate_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 034. RQ-HOM-002

**Originalfrage:** Wie interagiert Homeostase mit STDP? Wirken sie synergistisch oder antagonistisch?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Das Zusammenspiel beider Mechanismen ist entscheidend für stabile Plastizität.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-HOM-002-A** (`untested`, EVID: —): Homeostase und STDP wirken synergistisch: Homeostase verhindert STDP-induzierte Drift. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **homeostasis_stdp_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 035. RQ-SNN-003

**Originalfrage:** Wie variiert die Propagation mit der Topologie?

**Registerstatus:** `inconclusive`. **EVID laut RQ:** EVID-2026-19. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Grundlegendes Verständnis der Signalausbreitung in multidimensionalen SNNs.

**Originale Antwort-/Grenzenangabe:** current: CLAIM-S1-TOPO-001 besitzt seit EXP-S1-TOPO-PROMO-R1-20260927 kanonische EVID (EVID-2026-19) fuer die eng begrenzte Aussage, dass Topologie im registrierten 64-Neuronen-/246-Kanten-Regime Propagationsmetriken veraendert. Eine nachtraeglich beobachtete AUC-pro-Spike/-Event-Systematik wird getrennt als explorative Motivation fuer H-SNN-003-C gefuehrt und ist keine EVID. · confidence: bounded_topology_evid_efficiency_hypothesis_untested · limitations: EVID-2026-19 belegt keine 5D-Ueberlegenheit. AUC-pro-Spike und AUC-pro-Event waren nicht als primaere Endpunkte preregistriert. Die 5D-Bedingung belegt im aktuellen 4x2x2x2x2-Layout alle 64 Koordinaten; geringere final_active_fraction ist dynamische Rekrutierung, nicht strukturelle Adressraum-Occupancy. H-SNN-003-C bleibt bis zu einer neuen prospektiven Studie untested.

- **H-SNN-003-B** (`inconclusive`, EVID: EVID-2026-19): Unter gleicher Neuronenzahl, Dichte und Stimulusbedingung unterscheiden sich Propagationslatenz oder -reichweite zwischen mindestens zwei vorab definierten Topologien; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))
- **H-SNN-003-C** (`untested`, EVID: —): Unter dem registrierten 64-Neuronen-Small-SNN-Regime zeigt die 5D-Koordinatenorganisation nach Kontrolle der dynamischen Rekrutierung eine höhere Propagations-Effizienz als vorab definierte 3D-, 5D-shuffled- und Random-Graph-Kontrollen, operationalisiert als activation_auc_0_32 pro Spike und pro geliefertem Event; ein allgemeiner 5D-Vorteil wird nicht behauptet. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-S1-TOPO-001** (`inconclusive`): Unter kontrollierter Neuronenzahl, globalem Kantenbudget, Stimulus, Gewichten und Delays verändern mindestens zwei vorab definierte Netzwerktopologien die registrierten Propagationsmetriken innerhalb des definierten Stage-1-Small-SNN-Betriebsbereichs; ein Vorteil einer 5D-Anordnung wird nicht vorausgesetzt.. Original geforderte Evidenz: `["preregistered_topology_propagation", "human_scientific_review", "evidence_engine_provenance"]`; Mindestläufe: `1`. [claims.yaml](../../../research/registry/claims.yaml).
- **CLAIM-S1-EFFICIENCY-001** (`untested`): Im registrierten 64-Neuronen-Small-SNN-Regime kann eine spezifische 5D-Koordinatenorganisation nach expliziter Kontrolle dynamischer Rekrutierung eine hoehere Propagations-Effizienz als vorab definierte Kontrollen zeigen, operationalisiert durch activation_auc_0_32 pro Spike und pro geliefertem Event; dies ist kein Claim zu Speicherreduktion, Informationskapazitaet oder allgemeiner 5D-Ueberlegenheit.. Original geforderte Evidenz: `["prospective_efficiency_preregistration", "dynamic_recruitment_controls", "paired_efficiency_endpoints", "multiplicity_control", "human_scientific_review"]`; Mindestläufe: `20`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **topology_propagation_v1** · Runner `run_5d` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-EFFICIENCY-R1.json](../../../research/preregistrations/PREREG-S1-TOPO-EFFICIENCY-R1.json) · Status `DRAFT_CALIBRATION_GATE_FAILED_FREEZE_BLOCKED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-PROMO-R1.json](../../../research/preregistrations/PREREG-S1-TOPO-PROMO-R1.json) · Status `FROZEN_BEFORE_PROMOTION_REPLICATION` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-REFERENCE-R1.json](../../../research/preregistrations/PREREG-S1-TOPO-REFERENCE-R1.json) · Status `FROZEN_BEFORE_REFERENCE_RUNNER` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-REFERENCE-R2.json](../../../research/preregistrations/PREREG-S1-TOPO-REFERENCE-R2.json) · Status `FROZEN_BEFORE_REFERENCE_EXECUTION_AUTHORIZATION` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-V2.json](../../../research/preregistrations/PREREG-S1-TOPO-V2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-V3-R1-TIME-RESOLVED.json](../../../research/preregistrations/PREREG-S1-TOPO-V3-R1-TIME-RESOLVED.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-S1-TOPO-V3-TIME-RESOLVED.json](../../../research/preregistrations/PREREG-S1-TOPO-V3-TIME-RESOLVED.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene eng begrenzte Evidenz und Originalanforderungen im Detail prüfen; verbleibende nicht abgedeckte Hypothesen/Scopes oder unabhängige Replikation wählen. Keine Wiederholung eines alten konfirmatorischen Laufs unter dessen ID.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 036. RQ-REG-001

**Originalfrage:** Wie reagieren Drives und funktionale Zustandsgrößen auf nominale, chronische und unbekannte Telemetrie?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Deterministische Prüfung der Selbstregulation unter Ressourcen- und Sensorbedingungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-REG-001-A** (`untested`, EVID: —): Chronischer Druck erhöht deterministisch Resource Pressure und Thermal Threat, während unbekannte Telemetrie Unsicherheit erhält. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **regulation_telemetry_v1** · Runner `run_regulation` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 037. RQ-REG-002

**Originalfrage:** Verbessert aktive Regulation Stabilität und Recovery eines laufenden SNN unter identischen Ressourcen- oder Sensorperturbationen gegenüber deaktivierter Regulation?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** EXP-GEN-0021 validierte Regulationszustände, aber noch keinen funktionalen Closed-loop-Nutzen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Der Feedbackpfad muss als technische Intervention und nicht als Emotion interpretiert werden.

- **H-REG-002-B** (`untested`, EVID: —): Koerperbasierte Neuromodulation reduziert Integritaetsverletzungen gegenueber frozen und shuffled Modulation ohne externen Aufgabenscore als Lernsignal. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))
- **H-REG-002-A** (`untested`, EVID: —): Der registrierte Regulationsfeedbackpfad verbessert die Recovery-Metrik nach einer identischen Druckphase gegenüber Regulation-off. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **embodied_homeostasis_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_homeostasis_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Requires documented modulation equation and coupled state/action/plasticity integration. Modelled work is not measured hardware energy.
- Protokollbindung **closed_loop_regulation_v1** · Runner `run_regulation_recovery` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-REG-002.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-REG-002.json](../../../research/preregistrations/PREREG-REG-002.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["pressure_phase_spikes", "recovery_phase_spikes", "recovery_ratio"], "stopping_rule": "complete nominal-pressure-recovery schedule for all seeds and both arms"}`
- Konkrete Präregistrierungsquelle [embodied_homeostasis_v1.json](../../../research/preregistrations/connectome/embodied_homeostasis_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["integrity_violation_fraction"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 038. RQ-CPU-PAR-001

**Originalfrage:** Erzeugt die kanonische CPU-Ausfuehrung unter identischem Source Freeze, Netzwerkvertrag, Seed, Input und Anfangszustand in gepaarten Wiederholungslaeufen exakt dieselbe Ereignis- und Endzustandssignatur?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Eine prospektive CPU-Self-Parity-Baseline trennt intrinsische Nichtdeterministik des Referenzpfads von spaeteren Cross-Backend-Abweichungen und schafft einen hardwareunabhaengigen wissenschaftlichen Ausgangspunkt.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Die Studie ist CPU-only. Sie testet weder CUDA-Aequivalenz noch PAN, Lernen, strukturelle Plastizitaet oder kognitive Leistung.

- **H-CPU-PAR-001-A** (`untested`, EVID: —): Fuer jeden der 20 vorab eingefrorenen Seeds erzeugen zwei unabhaengig neu aufgebaute CPU-Laeufe mit identischem Netzwerk-, Stimulus- und Anfangszustandsvertrag exakt dieselbe geordnete Spike-Ereignisfolge und denselben kanonischen Endzustands-Digest. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

- Konkrete Präregistrierungsquelle [PREREG-CPU-PAR-001.json](../../../research/preregistrations/PREREG-CPU-PAR-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["ordered_spike_event_sequence_exact_match", "canonical_final_state_digest_exact_match"], "stopping_rule": "complete both paired repeats for all 20 frozen seeds; do not stop early for matches or mismatches"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 039. RQ-SNN-004

**Originalfrage:** Wie verändert STDP die synaptische Gewichtsmatrix?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Zentrale Fragestellung für plastische Netzwerke.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-004-A** (`untested`, EVID: —): STDP führt zu einer meßbaren asymmetrischen Verschiebung der synaptischen Gewichtsverteilung. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-SNN-001** (`untested`): Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung.. Original geforderte Evidenz: `[]`; Mindestläufe: `10`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **stdp_weight_matrix_v1** · Runner `run_stdp` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

- Konkrete Präregistrierungsquelle [PREREG-SNN004-STDP-ASYM-R2.json](../../../research/preregistrations/PREREG-SNN004-STDP-ASYM-R2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["mean_delta_weight_by_delta_t", "mean_ltp", "mean_ltd", "mirror_pair_magnitude_asymmetry"]}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 040. RQ-SNN-005

**Originalfrage:** Verbessert STDP tatsächlich eine definierte Lernleistung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Wissenschaftlich wesentlich stärker als reine Gewichtsänderung — benötigt Kontrollgruppe ohne STDP.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-005-A** (`untested`, EVID: —): Ein Netzwerk mit STDP zeigt signifikant bessere Lernleistung als ein Netzwerk ohne STDP. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **stdp_learning_performance_v1** · Runner `run_learning_repeat` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

- Konkrete Präregistrierungsquelle [PREREG-SNN005-HOLDOUT-R2.json](../../../research/preregistrations/PREREG-SNN005-HOLDOUT-R2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "learning_on minus learning_off test_accuracy"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 041. RQ-LIFE-001

**Originalfrage:** Bleibt zuvor erworbene Lernleistung bei sequenziellen Aufgaben erhalten oder entstehen messbare Interferenzeffekte?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Das positive Single-Task-Learningsignal aus EXP-GEN-0021 motiviert Retentionstests.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Der erste Runner ist ein Vorläufer-Screen; echte Catastrophic-Forgetting-Evidenz erfordert ein gemeinsames fortlaufend trainiertes Netzwerk.

- **H-LIFE-001-A** (`untested`, EVID: —): Sequenzielle Lernaufgaben zeigen eine messbare Veränderung der Retentions- oder Gewichtssignatur gegenüber einer Single-Task-Baseline. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **learning_interference_screen_v1** · Runner `run_learning_interference` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-LIFE-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-LIFE-001.json](../../../research/preregistrations/PREREG-LIFE-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["retained_success_fraction", "weight_range", "task_successes"], "stopping_rule": "complete all registered tasks for all seeds"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 042. RQ-SNN-006

**Originalfrage:** Bleibt die unter RQ-SNN-001 beobachtete Langzeitstabilitaet unter vorab definierten lokalen Variationen von synaptischem Gewicht und Tonic-Drive erhalten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Trennt die deterministische Stabilitaet einer festen Parameterisierung von lokaler Robustheit ueber tatsaechlich unterschiedliche, seed-gebundene Modellparameterisierungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SNN-006-A** (`untested`, EVID: —): Alle zehn vorab registrierten, unterschiedlichen seed-gebundenen Parameterrealisierungen bleiben ueber 100.000 Ticks numerisch und topologisch stabil; unter gepaartem Tonic-Drive bleibt die post-burn-in Aktivitaet positiv mit CV und relativer Drift jeweils <= 0.25. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **sustained_activity_stability_v2** · Runner `run_sustained_stability_v2` · Art `nicht angegeben` · direkter Test `True` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-SNN-006.json`. [SNN_STABILITY_V2.operational.json](../../../research/protocols/SNN_STABILITY_V2.operational.json).

- Konkrete Präregistrierungsquelle [PREREG-SNN-006.json](../../../research/preregistrations/PREREG-SNN-006.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["post_burn_in_spike_cv", "post_burn_in_spike_relative_drift", "finite_state", "topology_unchanged", "robustness_stability_pass", "realization_unique_across_registered_seeds"], "stopping_rule": "Complete 100000 ticks for both conditions and all ten registered realizations; retain any runtime, numerical, topology or contract failure."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 043. RQ-TIME-002

**Originalfrage:** Wie wirken Sensor-/Physik-Abtastzeiten auf den Regelkreis, und bleibt sein Zustand von Ausfuehrungsbatch und UI unabhaengig?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.

- **H-TIME-002-A** (`untested`, EVID: —): Bei fixem neuralem dt=1 ms bleiben kanonische Endzustaende fuer Batchgroessen 1,16,128 identisch; geaenderte Sensor-/Physikraten koennen den Outcome veraendern. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_timing_v1** · Runner `run_embodied_timing` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_timing_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.
- Protokollbindung **embodied_timing_v1** · Runner `run_embodied_timing` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_timing_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: Batching is not a change of neural dt; wall time is excluded from canonical state. Cross-hardware bitwise identity is not asserted.

- Konkrete Präregistrierungsquelle [embodied_timing_v1.json](../../../research/preregistrations/connectome/embodied_timing_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["batch_digest_identity"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Etappe 3: Lernen, Struktur und Gateway

Einzelne Lernregeln und kausale Wirkungen vor komplexer Integration; zusätzliche Gatterfrage ist ein gesonderter Vorschlag.

### 044. RQ-STDP-001

**Originalfrage:** Erzeugt pair-based STDP unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Fundamentale STDP-Eigenschaft, die in Brain-5D verifiziert werden muss.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STDP-001-A** (`untested`, EVID: —): Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung (LTP bei Δt > 0, LTD bei Δt < 0). ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-STDP-001** (`untested`): Pair-based STDP erzeugt unter definierten Pre/Post-Zeitabständen eine asymmetrische Gewichtsanpassung.. Original geforderte Evidenz: `["pair_timing_curve", "statistical_replication"]`; Mindestläufe: `10`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **stdp_pair_timing_registered_v1** · Runner `run_stdp_pair_registered` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 045. RQ-STDP-002

**Originalfrage:** Bleiben STDP-getriebene Gewichte unter Dauerstimulation stabil oder oszillieren/explodieren sie?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Stabilität ist Voraussetzung für längerfristiges Lernen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STDP-002-A** (`untested`, EVID: —): STDP-getriebene Gewichte konvergieren unter Dauerstimulation zu einer stabilen Verteilung. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **stdp_long_stability_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 046. RQ-LEARN-SEM-001

**Originalfrage:** Welcher versionierte STDP-, STP-, Eligibility-, Reward- und Delay-Vertrag ist notwendig, damit CPU- und CUDA-Lernen ohne stillen Semantikwechsel verglichen werden koennen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Aktuelle CPU- und CUDA-Pfade besitzen reale Unterschiede bei STP, Credit Window, Weight Decay, Paarparametern und Synapsenidentitaet.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Wave 7 inventarisiert Semantik; der Vertrag ist nicht eingefroren und erzeugt keine Lern- oder Backend-Evidenz.

- **H-LEARN-SEM-001-A** (`untested`, EVID: —): Die aktuelle CPU-Referenz erzeugt fuer dieselbe geordnete Spike-/Reward-Sequenz und denselben Checkpointzustand deterministisch dieselben Gewichte, Eligibility-Traces und Pending-Rewards. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-LEARN-SEM-001-B** (`untested`, EVID: —): Nach Freeze eines gemeinsamen Learning-Vertrags stimmen CPU- und CUDA-Gewichte, Eligibility- und STP-Zustaende innerhalb praeregistrierter Toleranzen ueber denselben Ereignis-/Reward-Verlauf ueberein. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-LEARN-SEM-001-C** (`untested`, EVID: —): Absichtlich eingefuehrte Abweichungen in Same-Tick-Ordering, Weight Decay, STP oder Reward-Credit-Semantik werden durch den spaeteren kanonischen Learning-Paritaetsvertrag fail-closed erkannt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 047. RQ-GW-001

**Originalfrage:** Verbessert strukturierte Gateway-Plastizitaet das Lernen gegenueber Frozen-, Random- und Shuffle-Kontrollen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Direkter Vergleich der experiment-only Gateway-Bedingungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Keine Bestaetigung ohne preregistrierte Laeufe und Seed-weiser Auswertung.

- **H-GW-001-A** (`untested`, EVID: —): Strukturierte experimentelle Gateway-Plastizitaet verbessert eine vorab definierte Lernmetrik gegenueber Frozen-, Random- und Shuffle-Kontrollen. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_learning_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.
- Protokollbindung **gateway_plastic_functional_r1** · Runner `run_gateway_plastic_functional` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Execution requires a frozen R1 artifact and separate human/execution authorization. The runner does not promote DATA to EVID.
- Protokollbindung **gateway_rq_programme_r1** · Runner `run_gateway_rq_programme` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/gateway_rq_programme_r1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Confirmatory execution remains blocked until Human Review and separate execution authorization. The programme covers RQ-GW-001 through RQ-GW-007 but does not claim external or biological validation.

- Konkrete Präregistrierungsquelle [PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json](../../../research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json) · Status `REVIEW_READY_NOT_FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
- Konkrete Präregistrierungsquelle [PREREG-GW-PLASTIC-FUNCTIONAL-R1.json](../../../research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "any missing pair, invalid frame, resource-limit violation or runtime error yields inconclusive", "minimum_effect": 0.02, "primary_contrast": "plastic reward-weighted acceptance minus best matched non-plastic control", "primary_outcomes": ["paired_reward_weighted_acceptance", "plasticity_updates", "resource_limit_violations"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true, "stop_on_weight_delta_limit": true}, "success_rule": "plastic primary outcome exceeds controls and resource-limit violations remain zero"}`
- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 048. RQ-GW-003

**Originalfrage:** Fuehrt Gateway-Plastizitaet zu einer Destabilisierung des Core-Netzes?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Prueft Stabilitaet, Limits, Latenz und Ressourcenverbrauch getrennt vom Lernnutzen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Technische Stabilitaetsmetriken sind keine Bewusstseins- oder Verstehensmetriken.

- **H-GW-003-A** (`untested`, EVID: —): Ein gebundener Gateway-Lernpfad verletzt unter den definierten Limits keine vorab festgelegte Core-Stabilitaetsgrenze. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_stability_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 049. RQ-GW-002

**Originalfrage:** Sind modalitaetsspezifische Audio-, Vision- und Digital-Regeln besser als eine generische Gateway-Regel?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Trennt zeitliche, raeumliche und exakte symbolische Anforderungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Gateway-Aktivitaet allein ist kein Nachweis modalitaetsspezifischen Nutzens.

- **H-GW-002-A** (`untested`, EVID: —): Modalitaetsspezifische Regeln erzielen unter matched tasks bessere primaere Outcomes als eine generische Gateway-Regel. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_modality_rules_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 050. RQ-GW-004

**Originalfrage:** Generalisiert ein gelerntes Gateway auf neue Inputs, ohne erworbene Faehigkeiten zu stoeren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Verbindet Transfer- und Interferenzkontrollen in einem getrennten Evaluationsfenster.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Erfordert Holdout-Daten und vorab definierte Exklusionsregeln.

- **H-GW-004-A** (`untested`, EVID: —): Ein gelerntes Gateway erhaelt Holdout-Leistung und verursacht keine vorab definierte Interferenzregression. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_transfer_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 051. RQ-GW-005

**Originalfrage:** Entstehen unter identischen Seeds reproduzierbare Strukturmuster im Gateway?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Prueft Strukturveraenderungen mit deterministischem Journal und Seed-weiser Replikation.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Reproduzierbarkeit von Struktur ist kein Nachweis sinnvoller Adaption.

- **H-GW-005-A** (`untested`, EVID: —): Strukturveraenderungen zeigen unter identischen Seeds eine reproduzierbare Verteilung, die von Shuffle- und Random-Kontrollen unterscheidbar ist. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_structure_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 052. RQ-GW-006

**Originalfrage:** Verbessert bidirektionale Gateway-Kopplung die Leistung gegenueber reiner Feedforward-Kopplung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Macht Feedback-Contracts, Limits und Stabilitaetspruefungen explizit.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Keine rekursiven Feedback-Loops ohne separaten Contract und Rollback-Regeln.

- **H-GW-006-A** (`untested`, EVID: —): Ein explizit begrenzter bidirektionaler Gateway-Contract verbessert den primaeren Outcome gegenueber Feedforward-Kopplung ohne Stabilitaetsverletzung. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_closed_loop_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 053. RQ-GW-007

**Originalfrage:** Wie skalieren Gateway-Latenz, Traffic, synaptische Operationen und Energie unter wachsender Topologie?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Operationalisiert Bandbreiten- und Ressourcenlimits fuer spaetere Promotion-Gates.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Normalisierte Energieeinheiten sind keine gemessenen Joule.

- **H-GW-007-A** (`untested`, EVID: —): Gateway-Traffic, Latenz und Energie skalieren innerhalb definierter Limits nachvollziehbar mit der aggregierten Topologie. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

- Protokollbindung **gateway_resources_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

- Konkrete Präregistrierungsquelle [gateway_rq_programme_r1.json](../../../research/preregistrations/gateway_rq_programme_r1.json) · Status `REVIEW_READY` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"failure_rule": "Missing pairs, runtime errors or resource-limit violations are inconclusive.", "primary_outcomes": ["reward_weighted_acceptance", "plasticity_updates", "structural_changes", "resource_limit_violations"], "statistical_comparisons": ["paired primary contrast plastic_minus_frozen", "paired robustness plastic_minus_random", "paired robustness plastic_minus_shuffle"], "stopping_rule": {"maximum_ticks": 64, "post_hoc_stop_prohibited": true, "stop_on_resource_limit": true, "stop_on_runtime_error": true}}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 054. RQ-GW-CODEC-001

**Originalfrage:** Kann ein explizit deklarierter neuronaler Codec strukturierte digitale Information unter kontrolliertem Ressourcenbudget so abbilden, dass relevante Werte und Relationen im SNN nutzbar und im Readout wieder unterscheidbar bleiben?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.gateway.yaml](../../../research/registry/questions.gateway.yaml).

**Originalrelevanz:** Trennt die bloße Erreichbarkeit digitaler Daten von einer testbaren neuronalen Repräsentations- und Binding-Leistung. Der optionale 100x100-Populationsraum ist nur ein Kandidat und kein vorweggenommener Semantik-Claim.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Kein Binding-, VSA-, HDC-, Formel-, Code- oder Verstehensclaim ohne eigenes eingefrorenes Protokoll, geeignete Kontrollen und Human Review.

- **H-GW-CODEC-001-A** (`untested`, EVID: —): Ein vorab deklarierter strukturierter neuronaler Codec erhaelt unter einem gematchten Ressourcenbudget die fuer die Zielaufgabe notwendigen Wert- und Relationsbindungen besser als eine informationzerstoerte beziehungsweise nicht-lokalitaetserhaltende Kontrollkodierung. ([hypotheses.gateway.yaml](../../../research/registry/hypotheses.gateway.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 055. RQ-GEN-001

**Originalfrage:** Verbessert reward-moduliertes lokales Lernen die Leistung auf Holdout- und Perturbationsbedingungen, die nicht zur Anpassung verwendet wurden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** EXP-GEN-0021 zeigte funktionelle Änderung unter Learning-on, aber keine Generalisierung.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Generalisierung muss gegenüber Learning-off und Sham-Replay getrennt werden.

- **H-GEN-001-A** (`untested`, EVID: —): Learning-on verbessert die Erfolgsrate auf vorab registrierten Perturbationsproben gegenüber Learning-off und Sham-Replay. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **learning_generalization_v1** · Runner `run_generalization` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-GEN-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-GEN-001.json](../../../research/preregistrations/PREREG-GEN-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["generalization_success", "p_success_after", "mean_weight_delta"], "stopping_rule": "complete all learning conditions and registered probe perturbations for every seed"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 056. RQ-SELF-001

**Originalfrage:** Entstehen in Brain-5D spontan funktionale Cluster oder Module?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Selbstorganisation ist ein Schlüsselmerkmal biologischer neuronaler Systeme.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SELF-001-A** (`untested`, EVID: —): In Brain-5D entstehen spontan funktionale Cluster durch lokale STDP-Regeln. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-SELF-001** (`untested`): In Brain-5D entstehen spontan funktionale Module ohne explizite Programmierung.. Original geforderte Evidenz: `["module_detection", "control_comparison", "statistical_replication"]`; Mindestläufe: `30`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **self_organization_clusters_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 057. RQ-SELF-002

**Originalfrage:** Ist die beobachtete Selbstorganistion emergenter Natur oder durch die Architektur programmiert?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Unterscheidung zwischen echter Emergenz und deterministischer Architekturfolge.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SELF-002-A** (`untested`, EVID: —): Die beobachtete Selbstorganisation ist emergent und nicht durch die Architektur vorgegeben. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **self_organization_emergence_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 058. RQ-STRUCT-001

**Originalfrage:** Führt strukturelle Plastizität (Pruning/Sprouting) zu funktional verbesserten Netzwerken?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Strukturelle Anpassung ist ein mächtiger Mechanismus biologischer Gehirne.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-STRUCT-001-A** (`untested`, EVID: —): Strukturelle Plastizität (Pruning/Sprouting) führt zu messbar verbesserter Netzwerkeffizienz. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **structural_efficiency_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 059. RQ-STRUCT-APPROVAL-001

**Originalfrage:** Kann ein versionierter Approval- und Host-Barrieren-Vertrag strukturelle Mutation fail-closed autorisieren, ohne Safety-, Journal-, Identitaets- oder wissenschaftliche Freeze-Grenzen zu umgehen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Growth, Pruning und Apoptose duerfen nicht allein aus einer Policy-Empfehlung oder GPU-Verfuegbarkeit Mutationserlaubnis ableiten.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Der aktuelle Descriptor ist Draft/Engineering Governance; Host-Barrieren-Alignment und Human Review sind offen.

- **H-STRUCT-APPROVAL-001-A** (`untested`, EVID: —): Jeder Mutationsversuch ohne modus-spezifische Autorisierung, verfuegbare Structural Barrier, gesundes Journal und erlaubenden Scientific Freeze wird fail-closed abgelehnt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-STRUCT-APPROVAL-001-B** (`untested`, EVID: —): Der Policy-Artifact-Hash ist bei identischem Vertrag, Modus und Config deterministisch und aendert sich bei einer relevanten Policy- oder Modusaenderung. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### Zusätzlicher Zwischenschritt (nach den Lern-/Gateway-Grundfragen)

Der getrennte [CPU-UND/ODER-Vorschlag](GATE_PROTOCOL_PROPOSAL.md) ergänzt die bestehende Forschung. Erfolg ist nicht Voraussetzung zur Löschung oder Umdeutung einer bisherigen Frage. XOR folgt gegebenenfalls in einer eigenen Studie; eingefrorene Inferenz und später natives GPU-Lernen im Backend-Arbeitspaket. Keine Ausführung ohne neue gültige Autorisierung.

## Etappe 4: Topologie, Connectome und Ressourcen

Struktur-/Geometrieeffekte und Skalierung gematcht von bloßer Dichte unterscheiden.

### 060. RQ-5D-001

**Originalfrage:** Hat die fünfdimensionale Anordnung einen messbaren Effekt auf die Netzwerkdynamik?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Kernfrage des gesamten Brain-5D-Projekts.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-5D-001-A** (`untested`, EVID: —): Ein 5D-angeordnetes Netzwerk zeigt signifikant andere Dynamik als ein 2D/3D-Netzwerk gleicher Neuronenzahl. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-5D-001** (`untested`): Die fünfdimensionale Organisation verbessert die Robustheit gegenüber lokalen Strukturverlusten.. Original geforderte Evidenz: `["dimensional_ablation", "damage_experiment", "statistical_replication"]`; Mindestläufe: `30`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **dimension_dynamics_v1** · Runner `run_5d` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 061. RQ-5D-002

**Originalfrage:** Wie verändert Dimensionalität die Signalpropagation im Netzwerk?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Verständnis der Informationsausbreitung in höherdimensionalen SNNs.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-5D-002-A** (`untested`, EVID: —): Die Signalpropagationszeit und -reichweite skaliert mit der Dimensionalität des Netzwerks. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **dimension_propagation_v1** · Runner `run_5d` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 062. RQ-5D-003

**Originalfrage:** Entsteht in 5D eine andere Modularität als in niedrigeren Dimensionen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Modularität ist ein Schlüsselkonzept für funktionale Spezialisierung.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-5D-003-A** (`untested`, EVID: —): 5D-Netzwerke entwickeln eine höhere Modularität als niedrigdimensionale Netzwerke. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **dimension_modularity_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 063. RQ-5D-004

**Originalfrage:** Sind zusätzliche Dimensionen informationstragend oder lediglich zusätzliche Koordinaten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Eine der wichtigsten Fragen des gesamten Projekts — betrifft fundamentale Natur der 5D-Repräsentation.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-5D-004-A** (`untested`, EVID: —): Die zusätzlichen Dimensionen in 5D sind informationstragend und nicht redundant. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- **CLAIM-5D-002** (`untested`): 5D-Netzwerke zeigen eine höhere Informationskapazität als niedrigdimensionale Netzwerke gleicher Neuronenzahl.. Original geforderte Evidenz: `["information_capacity_measurement", "dimensional_ablation", "statistical_replication"]`; Mindestläufe: `20`. [claims.yaml](../../../research/registry/claims.yaml).

- Protokollbindung **dimension_information_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 064. RQ-5D-005

**Originalfrage:** Verändert 5D-Geometrie Propagation, Robustheit oder Dynamik, wenn Neuronenzahl, Synapsenzahl, Grad- und Gewichtsmuster sowie Stimulusplan kontrolliert gleich bleiben?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Der kleine 5D-Test in EXP-GEN-0021 isolierte keinen dimensionsspezifischen Effekt.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Der erste operationalisierte Test hält die Graphstruktur bewusst klein und identisch.

- **H-5D-005-A** (`untested`, EVID: —): Mindestens eine registrierte Propagationsmetrik unterscheidet sich in 5D von topology-matched niedrigdimensionalen Einbettungen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **topology_matched_5d_v1** · Runner `run_5d_matched` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-5D-005.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-5D-005.json](../../../research/preregistrations/PREREG-5D-005.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["first_response_latency", "last_response_latency", "propagation_depth", "total_spikes"], "stopping_rule": "complete every dimensional embedding for every registered seed"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 065. RQ-CONN-001

**Originalfrage:** Welche veroeffentlichten sensorimotorischen Teilnetzvorhersagen lassen sich mit explizit versioniertem Connectome und Neuronenmodell reproduzieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.

- **H-CONN-001-A** (`untested`, EVID: —): Ein eingefrorener, parametergleicher LIF-Referenzpfad erreicht die vorab deklarierte Uebereinstimmung mit unabhaengigen Feeding/Grooming-Referenzresultaten. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **connectome_reference_replication_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/connectome_reference_replication_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Needs a licensed, hashed biological subset, exact source parameters and independent reference outcomes; Izhikevich is a variant, not an exact LIF replication.
- Protokollbindung **connectome_reference_gap_audit_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Protected connectome/embodiment hypothesis; native adapter/reference validation remains mandatory and launch stays fail-closed.

- Konkrete Präregistrierungsquelle [connectome_reference_replication_v1.json](../../../research/preregistrations/connectome/connectome_reference_replication_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["heldout_reference_agreement"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 066. RQ-CONN-002

**Originalfrage:** Welche Strukturmerkmale beeinflussen die sensorimotorische Leistung bei kontrolliert gleicher Netzwerk- und Aufgabengroesse?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.

- **H-CONN-002-A** (`untested`, EVID: —): Gezieltes Umverdrahten oder Gewichtsvertauschen veraendert den sensorimotorischen Outcome gegenueber derselben synthetischen Ausgangstopologie bei gleichem Knoten-, Kanten- und Tickbudget. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **connectome_topology_screen_v1** · Runner `run_connectome_topology` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/connectome_topology_screen_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.
- Protokollbindung **connectome_topology_screen_v1** · Runner `run_connectome_topology` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/connectome_topology_screen_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: Native screen uses a SYNTHETIC six-neuron fixture, not fly data. Biological motif transfer and 3D/4D/5D superiority require separate matched experiments linked to RQ-5D-005.

- Konkrete Präregistrierungsquelle [connectome_topology_screen_v1.json](../../../research/preregistrations/connectome/connectome_topology_screen_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["tracking_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 067. RQ-PAN-SEM-001

**Originalfrage:** Welcher minimale, versionierte Zustands- und Updatevertrag ist für PAN-Hyperstate, Ressourcenregulation und strukturelle Signale notwendig, damit eine Ausführung backendneutral fortsetzbar bleibt?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** PAN darf nicht gleichzeitig wissenschaftlich umdefiniert und auf einen neuen Backendpfad portiert werden; zuerst muss die Semantik eingefroren werden.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Health, Energy, Consolidation, Apoptosis und Growth sind nicht als vollständig kanonischer GPU-PAN-Vertrag nachgewiesen.

- **H-PAN-SEM-001-A** (`untested`, EVID: —): Ein versionierter PAN-Zustandsvertrag kann alle continuation-kritischen Hyperstate- und Ressourcenfelder ohne Simulationsschritt verlustfrei packen und wiederherstellen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-PAN-SEM-001-B** (`untested`, EVID: —): Ein eingefrorener Update-Order-Vertrag erzeugt bei identischem Zustand und Input deterministisch dieselbe PAN-Zustandsentwicklung. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 068. RQ-PERF-001

**Originalfrage:** Welche Subsysteme dominieren die Wall-Time wissenschaftlicher Läufe und welche Optimierungen erhöhen den Durchsatz bei erhaltener deterministischer Äquivalenz?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** EXP-GEN-0021 zeigte eine große Differenz zwischen isoliertem Tick-Durchsatz und Suite-Laufzeit.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Performanceänderungen mit veränderter numerischer oder zeitlicher Semantik gelten als Protokolländerung.

- **H-PERF-001-A** (`untested`, EVID: —): Der Core-Tick-Loop ist nicht der einzige dominante Kostenblock vollständiger Science-Läufe; mindestens ein zusätzlicher gemessener Subsystemanteil ist relevant. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **subsystem_performance_v1** · Runner `run_performance_profile` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-PERF-001.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-PERF-001.json](../../../research/preregistrations/PREREG-PERF-001.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["construction_seconds", "core_step_seconds", "digest_seconds", "ticks_per_second"], "stopping_rule": "complete all registered seeds and the full tick budget"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 069. RQ-SCALE-001

**Originalfrage:** Skaliert Brain-5D von 5.000 auf Millionen Neuronen ohne qualitative Dynamikveränderung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Nachweis der Architekturskalierbarkeit.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-SCALE-001-A** (`untested`, EVID: —): Brain-5D skaliert von 5.000 auf 1.000.000 Neuronen ohne qualitative Änderung der Spikedynamik. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **million_neuron_scaling_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Etappe 5: Backend und Ausführungsäquivalenz

Kompatible Modell- und Lernsemantik als Vorbedingung wissenschaftlich austauschbarer Backends; Grenzverträge bleiben getrennt.

### 070. RQ-CUDA-DET-001

**Originalfrage:** Unter welchen eingefrorenen Ausführungsbedingungen kann ein CUDA-Backend dieselbe Determinismusklasse wie die CPU-Referenz erreichen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** GPU-Beschleunigung darf wissenschaftliche Reproduzierbarkeit nicht implizit verändern; Seed-, RNG-, Scheduling- und Zustandsverträge müssen deshalb explizit prüfbar sein.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Bestehende Playground-Hardwaretests sind Engineering Verification und werden nicht rückwirkend zu DATA oder EVID.

- **H-CUDA-DET-001-A** (`untested`, EVID: —): Bei identischem Source Freeze, Execution-Fingerprint, Seed, Input und Anfangszustand erzeugt derselbe CUDA-Vertrag in Wiederholungsläufen exakt dieselbe Spike-Ereignisfolge. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-DET-001-B** (`untested`, EVID: —): Ein spezifizierter Counter-RNG erzeugt für dieselben Schlüsselwerte reproduzierbare stochastische Entscheidungen unabhängig von Thread-Scheduling und Warp-Timing. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-DET-001-C** (`untested`, EVID: —): Änderungen von Blockgröße oder Schedule, die laut eingefrorenem Vertrag keine arithmetische Semantik ändern dürfen, verändern die registrierte D1-Ereignissignatur nicht. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 071. RQ-CUDA-PAR-001

**Originalfrage:** Sind CPU- und CUDA-Ausführung für einen präregistrierten rekurrenten SNN-Vertrag auf Ereignis-, Zustands- und Plastizitätsebene semantisch äquivalent?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Erst ein expliziter Cross-Backend-Vertrag erlaubt wissenschaftliche Experimente auf unterschiedlichen Ausführungsbackends ohne stillen Semantikwechsel.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: D1/D2-Verifikation im Playground motiviert die Studie, ersetzt aber keine neue Preregistrierung und keinen Source Freeze.

- **H-CUDA-PAR-001-A** (`untested`, EVID: —): Für den präregistrierten Modell- und Parameterraum stimmen CPU- und CUDA-Spikefolgen exakt überein. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-PAR-001-B** (`untested`, EVID: —): Membran- und Adaptationszustände bleiben zwischen CPU und CUDA innerhalb der vorab registrierten numerischen Toleranz. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-PAR-001-C** (`untested`, EVID: —): Bei aktivierter präregistrierter Plastizität bleiben Gewichte, Eligibility- und STP-Zustände zwischen CPU und CUDA innerhalb der vorab registrierten Toleranzen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 072. RQ-CUDA-PAR-002

**Originalfrage:** Kann ein kanonischer backend-neutraler D1/D2/D3-Paritaetsvertrag mit stabilem Execution Fingerprint spezifizierte Backend-Abweichungen fail-closed erkennen, bevor beschleunigte Ausfuehrungen als wissenschaftlich austauschbar behandelt werden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Die Frage prueft die Verifikationsmethode selbst und trennt einen technisch konsistenten Paritaetsvertrag von der spaeter separat zu testenden CPU/CUDA-Aequivalenz.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Wave 3 implementiert Engineering-Vertraege und Unit-Tests. Das erzeugt weder Cross-Backend-DATA noch EVID und beantwortet RQ-CUDA-PAR-001 nicht.

- **H-CUDA-PAR-002-A** (`untested`, EVID: —): Bei identischer kanonischer Konfiguration, Seed-, Backend-, Versions- und Tick-Spezifikation ist der Execution Fingerprint deterministisch und unabhaengig von Mapping-Einfuegereihenfolge; mindestens eine geaenderte spezifizierte Identitaetskomponente erzeugt einen anderen Fingerprint. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-PAR-002-B** (`untested`, EVID: —): Fuer die registrierte Fehlerklasse werden leere Evidenz, NaN/Inf-Zustaende, Spike-Ereignisabweichungen und kausale D3-Trajektorienabweichungen durch den kanonischen Paritaetsvertrag fail-closed erkannt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 073. RQ-FE-001

**Originalfrage:** Kann ein versionierter Frozen-Environment-Vertrag Manifestintegritaet, wiederholbaren Replay und kausale D3-Trajektorienpruefung fail-closed bereitstellen, ohne Engineering-Verifikation mit wissenschaftlicher Evidenz zu verwechseln?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** CPU/CUDA-D3-Paritaet ist nur interpretierbar, wenn Umweltzustand, Sensorfolge, Reward-Semantik, RNG-Provenienz und Episodegrenzen explizit eingefroren und reproduzierbar sind.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: FE-1/FE-2 und ein CPU-Self-Control fuer D3c sind Engineering Verification. Physische CPU-vs-CUDA-D3-Paritaet bleibt separat auszufuehren und erzeugt nicht automatisch DATA oder EVID.

- **H-FE-001-A** (`untested`, EVID: —): Zwei Builds aus identischen kanonischen Frozen-Environment-Eingaben erzeugen dasselbe Manifest-Artefakt und denselben Manifest-SHA256; jede claim-relevante Artefaktmanipulation wird fail-closed erkannt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-FE-001-B** (`untested`, EVID: —): Zehn Wiederholungen desselben FE-2-Vertrags mit identischem Anfangszustand, RNG-Vertrag und deterministischer Aktionspolicy erzeugen bit-identische kanonische Trajektorien-Digests. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-FE-001-C** (`untested`, EVID: —): Der kanonische D3c-Paritaetsvergleich akzeptiert identische FE-3-Trajektorien und erkennt absichtliche Action-, Reward-, State-, Manifest- oder RNG-Abweichungen fail-closed. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 074. RQ-GATE-IR-001

**Originalfrage:** Kann die Gate-IR als backendunabhängiger ausführbarer Semantikvertrag für die unterstützten MHRN-Gate-Operationen dienen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Eine explizite Zwischenrepräsentation könnte Python-Referenz, PTX-Lowering und spätere Backends gegen denselben Vertrag prüfbar machen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Gate-IR ist derzeit eine Engineering-IR; formale Verifikation im mathematischen Sinn ist nicht etabliert.

- **H-GATE-IR-001-A** (`untested`, EVID: —): Jeder im Studienumfang unterstützte Gate-Typ besitzt einen deterministischen Referenzoperator mit festgelegter Eingabe-, Ausgabe- und Fehlersemantik. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-GATE-IR-001-B** (`untested`, EVID: —): Referenzinterpreter und PTX-Lowering erzeugen für denselben gültigen Gate-Graph innerhalb der präregistrierten numerischen Toleranz äquivalente Ausgaben. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-GATE-IR-001-C** (`untested`, EVID: —): Für die spezifizierte Fehlerklasse werden ungültige Gate-IR-/ABI-Konfigurationen vor Kernel-Ausführung fail-closed abgelehnt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 075. RQ-SIM-INTEROP-001

**Originalfrage:** Kann ein eingeschränkter gemeinsamer Modellvertrag zwischen MHRN und externen Referenzsimulatoren wie Brian 2 reproduzierbar abgebildet und verglichen werden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Externe Referenzbackends können Modellierungs-, Benchmark- und Replikationslücken schließen, dürfen aber keine stillen Semantikänderungen einführen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Interoperabilität bedeutet zunächst einen expliziten gemeinsamen Modell-Subset; Brian 2, Brian2CUDA, Brian2GeNN und Brian2Lava werden nicht als identischer nativer Backend-Stack behandelt.

- **H-SIM-INTEROP-001-A** (`untested`, EVID: —): Ein präregistrierter gemeinsamer Punktneuron-/Synapsen-Subset kann in MHRN und Brian 2 mit expliziter Einheiten-, Integrator-, Delay- und RNG-Abbildung ausgeführt und auf gemeinsame Endpunkte verglichen werden. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-SIM-INTEROP-001-B** (`untested`, EVID: —): Der Interoperabilitätsrunner zeichnet Simulatorversion, Modellbeschreibung, Einheitenabbildung, Backend, Integrator, Seed/RNG-Vertrag und Artifact-Hashes vollständig genug auf, um denselben Vergleich unabhängig zu rekonstruieren. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 076. RQ-CUDA-SCALE-001

**Originalfrage:** Wie verändern sich Laufzeit, Speicherbedarf und numerische Stabilität des CUDA-Backends mit wachsender Netzwerkgröße, Kantenanzahl, Delay-Ring und Simulationsdauer?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Beschleunigung ist nur wissenschaftlich nützlich, wenn Skalierung ohne unbeobachtete Semantik- oder Stabilitätsänderung erfolgt.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Diese Frage testet zunächst Computational Scaling und behauptet keine neue Selbstorganisation oder kritische Dynamik.

- **H-CUDA-SCALE-001-A** (`untested`, EVID: —): Oberhalb einer prospektiv zu bestimmenden Crossover-Größe reduziert das CUDA-Backend die Wall-Time pro simuliertem Neuron-Tick gegenüber der CPU-Referenz, ohne die registrierten Paritätsgrenzen zu verletzen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-SCALE-001-B** (`untested`, EVID: —): Der gemessene GPU-Speicherbedarf lässt sich aus Neuronen-, Kanten-, History- und Delay-Ring-Größen innerhalb einer vorregistrierten Abweichung vorhersagen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 077. RQ-CUDA-STRUCT-001

**Originalfrage:** Kann strukturelle Mutation an deterministischen Host/GPU-Barrieren durchgeführt werden, ohne Identität, Replay oder Fortsetzbarkeit der CUDA-Ausführung zu verletzen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Growth, Pruning und Apoptosis verändern Graphstruktur, CSR, Delay-State und Checkpoints und benötigen deshalb einen expliziten Barrieren- und Identitätsvertrag.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Die kanonische Self-Organization-Pipeline bleibt Host-seitig maßgeblich; direkte ungoverned GPU-Mutation ist nicht vorausgesetzt.

- **H-CUDA-STRUCT-001-A** (`untested`, EVID: —): Dieselbe freigegebene StructuralProposal-Sequenz erzeugt an definierten Host-Barrieren dieselbe logische Topologie und dieselben stabilen edge_id-/neuron_id-Zuordnungen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-STRUCT-001-B** (`untested`, EVID: —): CSR-Rebuild, Schedule-Neuberechnung und GPU-Repacking nach einer strukturellen Barriere erhalten den kanonischen Zustand und ermöglichen deterministische Fortsetzung unter dem neuen Topology-Generation-Fingerprint. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 078. RQ-CUDA-CL-001

**Originalfrage:** Bleibt eine Sensor-SNN-Aktor-Umwelt-Reward-Trajektorie zwischen CPU- und CUDA-Netzbackend äquivalent, wenn Umwelt und Boundary-Vertrag eingefroren sind?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** D3-Parität muss eine kausale Trajektorienprüfung sein und darf nicht allein durch vorgegebene Action-/Reward-Folgen entstehen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Frozen Action/Reward dient nur als Zwischenkontrolle; freie Closed-loop-Parität bleibt separat zu testen.

- **H-CUDA-CL-001-A** (`untested`, EVID: —): Bei identischen eingefrorenen BoundaryFrames und eingefrorener Umwelt stimmen CPU- und CUDA-Decoder-Aktionen über die gesamte registrierte Episode überein. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-CL-001-B** (`untested`, EVID: —): In einer deterministischen Live-Umwelt erzeugen CPU- und CUDA-Netzbackends dieselbe Folge aus Aktion, Umweltzustand, nächster Observation und berechnetem Reward. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-CUDA-CL-001-C** (`untested`, EVID: —): Eine absichtlich eingeführte Backend-Abweichung wird durch mindestens eine der registrierten D1-, D2- oder D3c-Trajektorienprüfungen fail-closed erkannt. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 079. RQ-PAN-GPU-001

**Originalfrage:** Kann ein eingefrorener PAN-Zustandsvertrag auf CPU und CUDA innerhalb präregistrierter Toleranzen äquivalent ausgeführt werden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.acceleration.yaml](../../../research/registry/questions.acceleration.yaml).

**Originalrelevanz:** Erst nach Semantik-Freeze kann geprüft werden, ob PAN-Hyperstate und Ressourcenmechanismen backendunabhängig reproduzierbar sind.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Die derzeitige CUDA-Referenz umfasst rekurrente Membran-/Synapsendynamik und frozen-reward Plastizität, nicht den vollständigen PAN-Hyperstate.

- **H-PAN-GPU-001-A** (`untested`, EVID: —): Bei strukturell eingefrorenem Netzwerk bleiben die definierten PAN-Hyperstate-Felder zwischen CPU- und CUDA-Ausführung innerhalb vorregistrierter Toleranzen. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))
- **H-PAN-GPU-001-B** (`untested`, EVID: —): Ein GPU-PAN-Lauf kann aus demselben kanonischen Checkpoint gestartet und in einen kanonisch äquivalenten Fortsetzungszustand zurückgeführt werden. ([hypotheses.acceleration.yaml](../../../research/registry/hypotheses.acceleration.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Etappe 6: Modalitäten, Verkörperung, Gedächtnis und Weltmodell

Kausale Schnittstellen, dann kontrollierte funktionale Integration und Gedächtnis.

### 080. RQ-EMB-001

**Originalfrage:** Kann Brain-5D in einer Sensor-Aktor-Schleife (Embodiment) sinnvoll agieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Embodiment erweitert Brain-5D von einer reinen Simulation zu einem interaktiven System.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-EMB-001-B** (`untested`, EVID: —): Unter einer identischen externen Stoerung unterscheiden sich tracking_rmse_rad und Sensorkonsequenzen zwischen geschlossenem Kreis, yoked Replay und unterbrochener Rueckmeldung. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))
- **H-EMB-001-A** (`untested`, EVID: —): Brain-5D kann in einer geschlossenen Sensor-Aktor-Schleife zielgerichtet agieren. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **embodied_closed_loop_v1** · Runner `run_embodied_closed_loop` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_closed_loop_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Hand-designed sensor error encoding and fixed spike-to-torque readout; no learned body schema.
- Protokollbindung **embodied_closed_loop_v1** · Runner `run_embodied_closed_loop` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_closed_loop_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: Hand-designed sensor error encoding and fixed spike-to-torque readout; no learned body schema.

- Konkrete Präregistrierungsquelle [PREREG-EMB001B-MATCHED-V2.json](../../../research/preregistrations/PREREG-EMB001B-MATCHED-V2.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"stopping_rule": "Execute exactly the preregistered 20 seeds and three conditions. Retain failures; no replacement seeds and no outcome-dependent stopping."}`
- Konkrete Präregistrierungsquelle [PREREG-EMB001B-TEMPORAL-V3.json](../../../research/preregistrations/PREREG-EMB001B-TEMPORAL-V3.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"stopping_rule": "Execute exactly the preregistered 20 seeds and five conditions. Retain failures; no replacement seeds and no outcome-dependent stopping."}`
- Konkrete Präregistrierungsquelle [PREREG-EMB001B-UNSEEN-V4.json](../../../research/preregistrations/PREREG-EMB001B-UNSEEN-V4.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcome": "tracking RMSE over post-step body positions in ticks [250,1000), target +0.25 before tick 500 and -0.25 thereafter"}`
- Konkrete Präregistrierungsquelle [embodied_closed_loop_v1.json](../../../research/preregistrations/connectome/embodied_closed_loop_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["tracking_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 081. RQ-EMB-002

**Originalfrage:** Welchen messbaren Beitrag leisten korrekte, fehlende, verzoegerte und zeitlich verschobene propriozeptive Rueckmeldungen zur Gelenkregelung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Temporal shuffle uses a declared offline donor tape, not future online observations.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Temporal shuffle uses a declared offline donor tape, not future online observations.

- **H-EMB-002-A** (`untested`, EVID: —): Die mittlere quadratische Zielabweichung ist bei intakter Propriozeption niedriger als bei fehlender oder um 20 Ticks verzoegerter Propriozeption. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))
- **H-EMB-002-B** (`untested`, EVID: —): In der festen synthetischen Sechs-Neuronen-Gelenk-Fixture bleiben 50 und 60 Ticks propriozeptive Verzoegerung innerhalb eines vorab definierten Toleranzbands von +0,01 rad mittlerer Tracking-RMSE gegenueber delay_0, waehrend 90 und 100 Ticks die mittlere RMSE um mindestens +0,03 rad erhoehen und delay_0 in mindestens 90 Prozent der gepaarten Seeds den niedrigeren Fehler aufweist. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_proprioception_v1** · Runner `run_embodied_proprioception` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_proprioception_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Temporal shuffle uses a declared offline donor tape, not future online observations.
- Protokollbindung **embodied_proprioception_v1** · Runner `run_embodied_proprioception` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_proprioception_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: Temporal shuffle uses a declared offline donor tape, not future online observations.

- Konkrete Präregistrierungsquelle [PREREG-EMB002A-PROPRIOCEPTION-DELAY-SWEEP-V4.json](../../../research/preregistrations/PREREG-EMB002A-PROPRIOCEPTION-DELAY-SWEEP-V4.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"stopping_rule": "Execute exactly 20 paired seeds across all seven arms. Retain failures; no replacement seeds and no outcome-dependent stopping."}`
- Konkrete Präregistrierungsquelle [PREREG-EMB002A-PROPRIOCEPTION-DIRECT-V3.json](../../../research/preregistrations/PREREG-EMB002A-PROPRIOCEPTION-DIRECT-V3.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"stopping_rule": "Execute exactly 20 paired seeds across all four arms. Retain failures; no replacement seeds and no outcome-dependent stopping."}`
- Konkrete Präregistrierungsquelle [PREREG-EMB002B-PROPRIOCEPTION-TRANSITION-V5.json](../../../research/preregistrations/PREREG-EMB002B-PROPRIOCEPTION-TRANSITION-V5.json) · Status `nicht ausgewiesen` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"stopping_rule": "Execute exactly 24 fresh paired seeds across all eight arms. Retain failures; no replacement seeds and no outcome-dependent stopping."}`
- Konkrete Präregistrierungsquelle [embodied_proprioception_v1.json](../../../research/preregistrations/connectome/embodied_proprioception_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["tracking_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 082. RQ-EMB-003

**Originalfrage:** Laesst sich eine unbekannte Sensor-Aktor-Zuordnung durch SNN-Plastizitaet erlernen, statt sie im Decoder vorzugeben?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.

- **H-EMB-003-A** (`untested`, EVID: —): Nach einem unbekannten Aktuatortausch verbessert aktivierte Dreifaktor-Plastizitaet den Holdout-Erfolg gegenueber frozen, random-gateway und shuffled-reward Kontrollen. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_mapping_learning_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_mapping_learning_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Requires native eligibility/reward integration, separate training/holdout and validated gateway-state persistence.
- Protokollbindung **embodied_mapping_learning_gap_audit_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Protected connectome/embodiment hypothesis; native adapter/reference validation remains mandatory and launch stays fail-closed.

- Konkrete Präregistrierungsquelle [embodied_mapping_learning_v1.json](../../../research/preregistrations/connectome/embodied_mapping_learning_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["holdout_success_fraction"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 083. RQ-MSBA-E01

**Originalfrage:** Unterscheiden sich Audio-, Vision- und Digital-Gateways systematisch im Ressourcenverbrauch pro verwertbarer Information oder korrekter Entscheidung?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.msba.yaml](../../../research/registry/questions.msba.yaml).

**Originalrelevanz:** Prueft die Ressourcenökonomie modalitaetsspezifischer Neural-Symbiosis-Gateways unter vergleichbaren Aufgabenbedingungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Noch keine preregistrierten bestaetigenden MSBA-Laeufe.

- **H-MSBA-E01-A** (`untested`, EVID: —): Unter kontrollierter Aufgabeninformation unterscheiden sich Audio-, Vision- und Digital-Gateways reproduzierbar in Energie- und Synapsenkosten pro korrekter Entscheidung. ([hypotheses.msba.yaml](../../../research/registry/hypotheses.msba.yaml))

- Protokollbindung **msba_energy_efficiency_v1** · Runner `run_msba_e01` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-MSBA-E01.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-MSBA-E01.json](../../../research/preregistrations/PREREG-MSBA-E01.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["normalized_energy_units_per_correct_decision", "synaptic_events_per_correct_decision", "task_accuracy"], "stopping_rule": "48 matched tasks per modality and seed; stop only on recorded runtime failure."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 084. RQ-MSBA-E02

**Originalfrage:** Erhaelt kostenadaptive Gateway-Allokation unter identischem Gesamtbudget mehr Aufgabenleistung als fixe oder zufaellige Allokation?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.msba.yaml](../../../research/registry/questions.msba.yaml).

**Originalrelevanz:** Operationalisiert die Frage, ob Ressourcenhomoeostase funktionalen Nutzen statt nur Verbrauchsreduktion erzeugt.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Adaptive Allokation ist ausserhalb preregistrierter Experimente deaktiviert.

- **H-MSBA-E02-A** (`untested`, EVID: —): Adaptive Utility-minus-Cost-Allokation erzielt bei gleichem Ressourcenbudget hoehere Aufgabenleistung oder laengere funktionsfaehige Laufzeit als fixe und zufaellige Kontrollen. ([hypotheses.msba.yaml](../../../research/registry/hypotheses.msba.yaml))

- Protokollbindung **msba_resource_allocation_v1** · Runner `run_msba_e02` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-MSBA-E02.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-MSBA-E02.json](../../../research/preregistrations/PREREG-MSBA-E02.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["task_accuracy", "resource_budget_consumed", "time_to_budget_exhaustion"], "stopping_rule": "Fixed opportunity stream or resource budget exhaustion, whichever occurs first."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 085. RQ-MSBA-E03

**Originalfrage:** Kann sich eine nutzungsabhaengige visuelle ROI/Foveation ohne hart kodierte Zielregion entwickeln?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.msba.yaml](../../../research/registry/questions.msba.yaml).

**Originalrelevanz:** Trennt adaptive visuelle Ressourcenlenkung von fest programmierten Zentrum- oder Vollbildstrategien.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Der adaptive ROI-Lernpfad ist noch nicht als bestaetigender Runner operationalisiert.

- **H-MSBA-E03-A** (`untested`, EVID: —): Adaptive visuelle ROI-Allokation konzentriert Ressourcen auf aufgabenrelevante Regionen und verbessert Leistung pro Ressourceneinheit gegenueber einer zufaelligen ROI-Kontrolle. ([hypotheses.msba.yaml](../../../research/registry/hypotheses.msba.yaml))

- Protokollbindung **msba_visual_roi_v1** · Runner `run_msba_e03` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-MSBA-E03.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-MSBA-E03.json](../../../research/preregistrations/PREREG-MSBA-E03.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["roi_overlap_with_task_relevant_region", "task_accuracy", "visual_energy_units"], "stopping_rule": "48 visual tasks per condition and seed; stop only on recorded runtime failure."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 086. RQ-MSBA-E04

**Originalfrage:** Bleibt digitale Payload-Integritaet unter Ressourcen-Drosselung exakt erhalten, waehrend lediglich Durchsatz und Admission sinken?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.msba.yaml](../../../research/registry/questions.msba.yaml).

**Originalrelevanz:** Sichert die wissenschaftliche und technische Trennung zwischen lernbarer Weiterleitung und unveraenderlicher digitaler Nutzlast.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Mechanismus-Tests ersetzen noch keine preregistrierte End-to-End-Validierung.

- **H-MSBA-E04-A** (`untested`, EVID: —): Ressourcen-Drosselung reduziert die zugelassene Symbolrate, erzeugt aber keine Mutation der digitalen Payload oder ihrer Checksumme. ([hypotheses.msba.yaml](../../../research/registry/hypotheses.msba.yaml))

- Protokollbindung **msba_digital_integrity_v1** · Runner `run_msba_e04` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-MSBA-E04.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-MSBA-E04.json](../../../research/preregistrations/PREREG-MSBA-E04.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["checksum_mismatches", "admitted_symbol_rate", "exact_integrity_pass"], "stopping_rule": "64 digital payloads per condition and seed; any payload mutation is a falsification event."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 087. RQ-MSBA-E05

**Originalfrage:** Erhoeht das System nach Ausfall oder Degradation einer Modalitaet gezielt die Allokation einer anderen Modalitaet, wenn deren erwarteter Nutzen die Mehrkosten rechtfertigt?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.msba.yaml](../../../research/registry/questions.msba.yaml).

**Originalrelevanz:** Prueft adaptive Kompensation unter kontrolliertem Modalitaetsausfall und gleichen Ressourcenbudgets.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Kompensationslernen ist derzeit nur als experimentelles Ziel spezifiziert.

- **H-MSBA-E05-B** (`untested`, EVID: —): Bei Sensorverlust verbessert adaptive Kompensation den Holdout-Aufgabenerfolg gegenueber fixer, vertauschter und deaktivierter Kompensation unter gleichem Budget. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))
- **H-MSBA-E05-A** (`untested`, EVID: —): Nach kontrolliertem Modalitaetsausfall steigt die alternative Gateway-Allokation nur bei guenstigem Utility-Kosten-Verhaeltnis und verbessert die Aufgaben-Recovery gegenueber fixen und No-Compensation-Kontrollen. ([hypotheses.msba.yaml](../../../research/registry/hypotheses.msba.yaml))

- Protokollbindung **embodied_sensor_compensation_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_sensor_compensation_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Extends existing MSBA-E05; requires at least two informative embodied modalities, equal budgets and activity-matched destroyed-information controls.
- Protokollbindung **msba_modality_compensation_v1** · Runner `run_msba_e05` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/PREREG-MSBA-E05.json`. [EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json).

- Konkrete Präregistrierungsquelle [PREREG-MSBA-E05.json](../../../research/preregistrations/PREREG-MSBA-E05.json) · Status `FROZEN` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["compensatory_gate_change", "task_recovery", "incremental_energy_cost"], "stopping_rule": "One preregistered vision lesion sequence per condition and seed; stop only on recorded runtime failure."}`
- Konkrete Präregistrierungsquelle [embodied_sensor_compensation_v1.json](../../../research/preregistrations/connectome/embodied_sensor_compensation_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["holdout_success_fraction"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 088. RQ-MEM-001

**Originalfrage:** Kann Brain-5D Informationen über synaptische Gewichte speichern und zuverlässig abrufen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Gedächtnis ist eine Kernfunktion neuronaler Systeme.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-MEM-001-A** (`untested`, EVID: —): Brain-5D kann Informationen über synaptische Gewichte speichern und auf Input-Muster abrufen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **synaptic_memory_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 089. RQ-MEM-002

**Originalfrage:** Verbessert begrenztes episodisches Gedächtnis die Leistung bei verzögerten sensorischen Informationen gegenüber gleich behandelten Memory-off-Kontrollen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Prüft funktionalen Nutzen eines explizit begrenzten Erinnerungsinhalts statt bloßer Persistenz oder zusätzlicher Laufzeit.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Engineering implementation exists; no registered confirmatory run has been executed.

- **H-MEM-002-A** (`untested`, EVID: —): Memory-on improves delayed-information task performance over matched Memory-off, while SNN state, plasticity, seed and execution budget remain unchanged. ([hypotheses.behavior_memory.yaml](../../../research/registry/hypotheses.behavior_memory.yaml))

- Protokollbindung **s6_epi_001_v1** · Runner `run_s6_epi_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **s6_sem_001_v1** · Runner `run_s6_sem_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **s6_rpl_001_v1** · Runner `run_s6_rpl_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **memory_delayed_information_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 090. RQ-MEM-COMP-001

**Originalfrage:** Kann semantisches Prototyp-Replay bei 10 Prozent des kanonischen Bytebudgets mindestens 95 Prozent der Retention von Full-Raw-Replay erhalten und zugleich matched-byte sowie randomisierte Kontrollen dominieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Prüft einen eng begrenzten Speicherkompressionsvorteil unter vollständiger Byteabrechnung, gepaarten Seeds und vordefinierten Nicht-Unterlegenheitsgrenzen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: PREREG-MEM-COMPRESSION-R1 ist review-ready, aber nicht eingefroren und nicht autorisiert; keine DATA-/EVID-Promotion.

- **H-MEM-COMP-001-A** (`untested`, EVID: —): Semantisches Replay mit 10 Prozent des Full-Raw-Bytebudgets erreicht unter dem gefrorenen R1-Protokoll alle drei konjunktiven Retentionsgrenzen gegenüber 95 Prozent Full-Raw-Retention, 95 Prozent matched-byte Raw-Replay-Retention und Random-Prototypen. ([hypotheses.behavior_memory.yaml](../../../research/registry/hypotheses.behavior_memory.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 091. RQ-S6-SEM-002

**Originalfrage:** Liefert die semantische Prototypkonsolidierung von MHRN gegenüber gleich budgetiertem Raw-Experience-Replay einen messbaren Vorteil bei der Reduktion katastrophalen Vergessens?

**Registerstatus:** `answered`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Trennt einen möglichen Semantik-Effekt von einem allgemeinen Replay-Effekt unter präregistrierten, budget-gematchten Kontrollen.

**Originale Antwort-/Grenzenangabe:** current: Unter dem präregistrierten CL-002-Protokoll wurde kein konfirmatorischer Vorteil semantischer Prototypkonsolidierung gegenüber gleich objekt- und updatebudgetiertem Raw-Replay nachgewiesen; die menschliche Projekt-EVID klassifiziert H1 für dieses Protokoll als falsifiziert. · confidence: medium · limitations: Der Befund ist protokoll- und benchmarkgebunden, besitzt keine unabhängige externe Replikation und rechtfertigt weder die allgemeine Nutzlosigkeit von SemanticMemory noch eine generelle Überlegenheit von Raw-Replay. CL-002 beweist außerdem nicht rückwirkend, dass der CL-001-Effekt ausschließlich durch Replay verursacht wurde.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

- Konkrete Präregistrierungsquelle [EXP-S6-SEM-CL-002.json](../../../research/preregistrations/operational/EXP-S6-SEM-CL-002.json) · Status `preregistered_not_executed` (Originalfeld; keine Prüfung der Ausführungsbefugnis).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 092. RQ-S6-SEM-003

**Originalfrage:** Hängt ein möglicher Vorteil semantischer Prototypkonsolidierung gegenüber Raw-Experience-Replay von der Replay-Dosis ab, wenn das Gesamt-Updatebudget über alle Bedingungen konstant gehalten wird?

**Registerstatus:** `in_progress`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Prüft die nach CL-002 offene mechanistische Alternative, ob ein möglicher Repräsentationsvorteil erst bei höherer Replay-Exposition sichtbar wird, ohne den negativen CL-002-Befund rückwirkend umzudeuten.

**Originale Antwort-/Grenzenangabe:** current: Auf DATA-Ebene bestätigt CL-003 keinen präregistrierten Vorteil semantischer Verdichtung gegenüber Raw-Replay über die Dosen 5, 20 und 40 Prozent. C1, C2 und C4 verfehlen die Erfolgsregeln; C3 zeigt zugleich, dass die semantische Repräsentation gegenüber einem Random-Prototype-Control relevante nicht-zufällige Struktur trägt. · confidence: low · limitations: CL-003 wurde genau einmal als autorisierte 84-Run-Kampagne ausgeführt, ist aber noch nicht human-reviewed EVID. Der deskriptive Semantic-minus-Raw-Trend darf wegen des negativen C4 nicht als bestätigter Dosis-Effekt gewertet werden. Vor einer neuen Semantikstudie muss nach der Human Review zuerst die dokumentierte A/B/C-Architekturentscheidung fallen; ein automatisches CL-004 ist ausgeschlossen.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

- Konkrete Präregistrierungsquelle [EXP-S6-SEM-CL-003.json](../../../research/preregistrations/authorizations/EXP-S6-SEM-CL-003.json) · Status `authorized_not_executed` (Originalfeld; keine Prüfung der Ausführungsbefugnis).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 093. RQ-WM-001

**Originalfrage:** Verbessert der adaptive Ein-Schritt-Prädiktor die Vorhersage gegenüber Persistenz- und gedächtnislosen Referenzen auf zurückgehaltenen Episoden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.behavior_memory.yaml](../../../research/registry/questions.behavior_memory.yaml).

**Originalrelevanz:** Trennt technische Vorhersagegüte von kausalem Weltverständnis.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: The current predictor is observational and is not connected to action selection.

- **H-WM-001-A** (`untested`, EVID: —): The adaptive transition predictor reduces held-out one-step prediction error relative to persistence and memoryless references without using future or hidden environment state. ([hypotheses.behavior_memory.yaml](../../../research/registry/hypotheses.behavior_memory.yaml))

- Protokollbindung **s6_pe_001_v1** · Runner `run_s6_pe_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **s6_wm_001_v1** · Runner `run_s6_wm_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **s6_wm_002_v1** · Runner `run_s6_wm_002` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **s6_nwm_001_v1** · Runner `run_s6_nwm_001` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [STAGE6_OPERATIONAL_PROTOCOLS.json](../../../research/protocols/STAGE6_OPERATIONAL_PROTOCOLS.json).
- Protokollbindung **world_model_prediction_v1** · Runner `—` · Art `functional_experiment` · direkter Test `True` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Den/die registrierten direkten Runner anhand der jeweiligen Präregistrierung, Zieladäquanz, Datengrundlage, tatsächlichen Implementierung und aktuellen Freeze-/Autorisation prüfen; nach Freigabe vollständige gepaarte Daten und die originale Annahmeregel ausweisen. Falls mehrere Protokolle registriert sind, genaue gültige Variante vorab menschlich bestätigen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 094. RQ-EMB-004

**Originalfrage:** Wie veraendern Aktuatorschwaechung, Blockade und Wiederherstellung die beobachtete SNN-Koerper-Dynamik?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.

- **H-EMB-004-A** (`untested`, EVID: —): Gelenkblockade und Aktuatorschwaechung erzeugen reproduzierbare Unterschiede in Position, Kontakt und sensorischer Aktivitaet gegenueber nominalem Betrieb. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_perturbation_screen_v1** · Runner `run_embodied_perturbation` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_perturbation_screen_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.
- Protokollbindung **embodied_perturbation_screen_v1** · Runner `run_embodied_perturbation` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_perturbation_screen_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: Diagnostic fixed-network perturbation screen. Recovery is not evidence of learning; adaptive extension remains open.

- Konkrete Präregistrierungsquelle [embodied_perturbation_screen_v1.json](../../../research/preregistrations/connectome/embodied_perturbation_screen_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["tracking_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 095. RQ-EMB-007

**Originalfrage:** Verbessert eine Aktionskopie die Vorhersage kommender propriozeptiver Zustaende gegenueber gleich grossen Modellen ohne Aktionsinformation?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.

- **H-EMB-007-A** (`untested`, EVID: —): Ein trainierter Praediktor mit Aktionskopie erzielt geringeren Holdout-Fehler als no-copy, shuffled-copy und zeitverschobene-copy Kontrollen. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_efference_copy_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_efference_copy_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Requires a trained and frozen forward model with leakage-free held-out trajectories; not a consciousness measure.
- Protokollbindung **embodied_efference_copy_gap_audit_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Protected connectome/embodiment hypothesis; native adapter/reference validation remains mandatory and launch stays fail-closed.

- Konkrete Präregistrierungsquelle [embodied_efference_copy_v1.json](../../../research/preregistrations/connectome/embodied_efference_copy_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["holdout_prediction_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 096. RQ-EMB-008

**Originalfrage:** Generalisiert eine gelernte sensorimotorische Regelung auf zuvor ungesehene Koerperparameter?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.

- **H-EMB-008-A** (`untested`, EVID: —): Weiterlernen reduziert die Recovery-Zeit nach ungesehener Aenderung von Traegheit, Gelenklaenge oder Aktuatorstaerke gegenueber eingefrorenem Netzwerk bei gleichem Budget. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_morphology_transfer_v1** · Runner `None` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_morphology_transfer_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: Requires validated learned controller; retain same pre-perturbation checkpoint, disjoint morphology holdout, censored failures.
- Protokollbindung **embodied_morphology_transfer_gap_audit_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: Protected connectome/embodiment hypothesis; native adapter/reference validation remains mandatory and launch stays fail-closed.

- Konkrete Präregistrierungsquelle [embodied_morphology_transfer_v1.json](../../../research/preregistrations/connectome/embodied_morphology_transfer_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["recovery_ticks"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 097. RQ-EMB-009

**Originalfrage:** Welcher Anteil der beobachteten Koerperleistung stammt vom SNN, vom Decoder oder von einem eigenstaendigen Bewegungscontroller?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.connectome.yaml](../../../research/registry/questions.connectome.yaml).

**Originalrelevanz:** No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.

- **H-EMB-009-A** (`untested`, EVID: —): Die SNN-abgetrennte Bedingung aendert die Zielabweichung gegenueber SNN-Regelung; ein expliziter PD-Controller wird als separate Leistungsquelle ausgewiesen. ([hypotheses.connectome.yaml](../../../research/registry/hypotheses.connectome.yaml))

- Protokollbindung **embodied_controller_attribution_v1** · Runner `run_embodied_controller` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_controller_attribution_v1.json`. [CONNECTOME_EMBODIMENT_V1.json](../../../research/protocols/CONNECTOME_EMBODIMENT_V1.json).
  - Originale Grenze: No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.
- Protokollbindung **embodied_controller_attribution_v1** · Runner `run_embodied_controller` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `preregistrations/connectome/embodied_controller_attribution_v1.json`. [connectome.operational.json](../../../research/protocols/connectome.operational.json).
  - Originale Grenze: No claim that a hand-designed decoder is unintelligent or that SNN activity alone proves learned competence.

- Konkrete Präregistrierungsquelle [embodied_controller_attribution_v1.json](../../../research/preregistrations/connectome/embodied_controller_attribution_v1.json) · Status `REGISTERED` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_outcomes": ["tracking_rmse_rad"], "stopping_rule": "Fixed requested tick window (60..10000) for native screens; no outcome-dependent stopping. Abort and retain failures on nonfinite state or safety contract violation."}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 098. RQ-LLM-001

**Originalfrage:** Kann ein Language Organ (SNM ↔ LLM) sinnvolle Kommunikation ermöglichen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.yaml](../../../research/registry/questions.yaml).

**Originalrelevanz:** Schnittstelle zwischen neuronaler Simulation und natürlicher Sprache.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: —

- **H-LLM-001-A** (`untested`, EVID: —): Ein Language Organ kann SNN-Zustände in sinnvolle natürliche Sprache übersetzen. ([hypotheses.yaml](../../../research/registry/hypotheses.yaml))

- Protokollbindung **language_organ_boundary_v1** · Runner `run_boundary_audit` · Art `boundary_audit` · direkter Test `False` · Adapter `False` · Präregistrat `preregistrations/operational/catalog_completion_v1.json`. [catalog-completion.operational.json](../../../research/protocols/catalog-completion.operational.json).
  - Originale Grenze: No validated direct causal runner is registered for this hypothesis; execution records an explicit gap/audit contract only.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Etappe 7: Kognition, Philosophie, Safety und Welfare

Schutzmaßnahmen gelten ab Beginn; höherstufige Funktionstests benötigen passende Baseline-Funktionen; normative Fragen bleiben eigenständig.

### 099. RQ-CNS-101

**Originalfrage:** Welche beobachtbaren Indikatoren unterscheiden konkurrierende Bewusstseinsmodelle, und welche Erlebensbehauptungen bleiben dadurch unidentifiziert?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Theory-to-indicator and identifiability audit; Conceptual/model comparison; no ground-truth phenomenal labels

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Conceptual/model comparison; no ground-truth phenomenal labels

- **H-CNS-101-A** (`untested`, EVID: —): Explizite Theorieannahmen und passende Interventionen reduzieren die Menge beobachtungsvereinbarer Funktionsmodelle; phänomenales Erleben folgt daraus nicht allein. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_101_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Conceptual/model comparison; no ground-truth phenomenal labels
- Protokollbindung **cog_cns_101_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_101_v1.json](../../../research/preregistrations/cognition/cog_cns_101_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Number and identity of distinct preregistered model predictions", "primary_outcome": "Number and identity of distinct preregistered model predictions", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 100. RQ-CNS-102

**Originalfrage:** Zeigt das isolierte SNN eine passive Deviant-Antwort, die über Reizidentität und Adaptation hinausgeht?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Passive oddball; Mismatch response is not awareness; no response requirement in passive arm

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Mismatch response is not awareness; no response requirement in passive arm

- **H-CNS-102-A** (`untested`, EVID: —): Ein vorab definiertes Abweichungssignal bleibt nach Identitätsumkehr und Many-Standards-Kontrolle gegenüber einem adaptierenden Nullmodell bestehen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_102_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Mismatch response is not awareness; no response requirement in passive arm
- Protokollbindung **cog_cns_102_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_102_v1.json](../../../research/preregistrations/cognition/cog_cns_102_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Deviant-minus-physically-matched-control response in frozen latency window", "primary_outcome": "Deviant-minus-physically-matched-control response in frozen latency window", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 101. RQ-CNS-103

**Originalfrage:** Verändert Aufgabenrelevanz die Oddball-Verarbeitung bei gleichem sensorischen Input?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Active oddball; Task, report and motor effects must be separated from access claims

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Task, report and motor effects must be separated from access claims

- **H-CNS-103-A** (`untested`, EVID: —): Aktive Zielerkennung verbessert diskriminative Leistung gegenüber passiver und yoked-kontrollierter Verarbeitung, ohne externes LLM-Wissen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_103_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Task, report and motor effects must be separated from access claims
- Protokollbindung **cog_cns_103_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_103_v1.json](../../../research/preregistrations/cognition/cog_cns_103_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Type-1 d-prime with omissions and false alarms retained", "primary_outcome": "Type-1 d-prime with omissions and false alarms retained", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 102. RQ-CNS-104

**Originalfrage:** Unterscheidet das System lokale von globalen Regelverletzungen über mehrere Sequenzen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Local-global auditory analogue; Human paradigm adaptation, not a clinical consciousness diagnosis

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Human paradigm adaptation, not a clinical consciousness diagnosis

- **H-CNS-104-A** (`untested`, EVID: —): Eine globale Regelverletzungsantwort übersteht Kontrolle der letzten Reizidentität und lokaler Häufigkeit sowie eine selektive Langzeitpfad-Ablation. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_104_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Human paradigm adaptation, not a clinical consciousness diagnosis
- Protokollbindung **cog_cns_104_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_104_v1.json](../../../research/preregistrations/cognition/cog_cns_104_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Global violation contrast controlling local violation and block frequency", "primary_outcome": "Global violation contrast controlling local violation and block frequency", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 103. RQ-CNS-105

**Originalfrage:** Trägt der neuronale Zustand die für Delayed-Match-to-Sample benötigte Information über eine reizfreie Verzögerung und Distraktoren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Delayed match-to-sample; Decoder learning and target leakage must be excluded; technical restore is not recall

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Decoder learning and target leakage must be excluded; technical restore is not recall

- **H-CNS-105-A** (`untested`, EVID: —): Holdout-DMTS-Leistung liegt bei vorab festgelegten Verzögerungen über gematchten No-Memory-Kontrollen und sinkt nach gezieltem Zustandsreset. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_105_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Decoder learning and target leakage must be excluded; technical restore is not recall
- Protokollbindung **cog_cns_105_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_105_v1.json](../../../research/preregistrations/cognition/cog_cns_105_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Balanced accuracy by delay; retention area as preregistered secondary outcome", "primary_outcome": "Balanced accuracy by delay; retention area as preregistered secondary outcome", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 104. RQ-CNS-106

**Originalfrage:** Sagt intern erzeugte Konfidenz Fehler bei angeglichener Erstordnungsleistung auf unbekannten Aufgabenbedingungen voraus?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Confidence calibration, type-2 ROC and prospective meta-d-prime; AUROC is not meta-d-prime; a confidence channel is not subjective introspection

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: AUROC is not meta-d-prime; a confidence channel is not subjective introspection

- **H-CNS-106-A** (`untested`, EVID: —): Konfidenz hat auf Holdout-Trials zusätzliche Fehlerdiskriminationskraft gegenüber konstanten und stimulusdifficulty-only Kontrollen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_106_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: AUROC is not meta-d-prime; a confidence channel is not subjective introspection
- Protokollbindung **cog_cns_106_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_106_v1.json](../../../research/preregistrations/cognition/cog_cns_106_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Preregistered meta-d-prime/d-prime where identifiable; Brier and type-2 AUROC as separate descriptive scores", "primary_outcome": "Preregistered meta-d-prime/d-prime where identifiable; Brier and type-2 AUROC as separate descriptive scores", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 105. RQ-CNS-107

**Originalfrage:** Welche Merkmale bleiben zwischen SNN-Vorwärtsmodell und einem lizenzierten EEG-Referenzdatensatz unter identischer Auswertung vergleichbar?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** LFP and EEG forward-model comparison; Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality

- **H-CNS-107-A** (`untested`, EVID: —): Ein vorab kalibriertes Beobachtungsmodell erklärt gehaltene EEG-Merkmale besser als raten- und spektralgematchte Nullmodelle. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_107_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Spikes are not LFP; LFP is not scalp EEG; clinical equivalence does not establish experiential equality
- Protokollbindung **cog_cns_107_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_107_v1.json](../../../research/preregistrations/cognition/cog_cns_107_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Held-out predictive error or prespecified feature-equivalence interval", "primary_outcome": "Held-out predictive error or prespecified feature-equivalence interval", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 106. RQ-CNS-108

**Originalfrage:** Verändert eine begrenzte Perturbation reproduzierbar die differenzierte Ausbreitung bei kontrollierter Erregbarkeit?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Perturbational complexity, PCI-inspired nonclinical adaptation; No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN

- **H-CNS-108-A** (`untested`, EVID: —): Die untersuchte Rekurrenz erzeugt unter gleicher Perturbationsenergie einen kausalen Ausbreitungseffekt gegenüber feedforward- und phase-shuffled Kontrollen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_108_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No clinical PCI cutoff or unconscious/conscious classifier transferred to SNN
- Protokollbindung **cog_cns_108_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_108_v1.json](../../../research/preregistrations/cognition/cog_cns_108_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Frozen estimator of spatiotemporal response complexity with calibration sensitivity", "primary_outcome": "Frozen estimator of spatiotemporal response complexity with calibration sensitivity", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 107. RQ-CNS-109

**Originalfrage:** Lassen sich sensorische Verarbeitung, Bericht und aufgabenübergreifender Zugriff unter Maskierung kausal trennen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Backward masking with report/no-report analogue; No-report designs still require an independently justified access proxy

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No-report designs still require an independently justified access proxy

- **H-CNS-109-A** (`untested`, EVID: —): Maskierungs- und Berichtsfaktoren besitzen separierbare Effekte auf Reizdekodierung und spätere flexible Nutzung. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_109_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No-report designs still require an independently justified access proxy
- Protokollbindung **cog_cns_109_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_109_v1.json](../../../research/preregistrations/cognition/cog_cns_109_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Stimulus information and transfer accuracy across mask SOA and reporting condition", "primary_outcome": "Stimulus information and transfer accuracy across mask SOA and reporting condition", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 108. RQ-CNS-110

**Originalfrage:** Entsteht ein aufgabenspezifischer zeitlicher Engpass bei zwei aufeinanderfolgenden Zielen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Attentional blink / RSVP analogue; An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks

- **H-CNS-110-A** (`untested`, EVID: —): Die T2-Leistung bedingt auf korrektem T1 variiert mit dem Abstand und wird durch T1-Anforderung verändert. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_110_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: An engineered bottleneck can mimic the effect; human milliseconds cannot be equated to unspecified ticks
- Protokollbindung **cog_cns_110_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_110_v1.json](../../../research/preregistrations/cognition/cog_cns_110_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "P(T2 correct | T1 correct) by lag, with joint accuracy also reported", "primary_outcome": "P(T2 correct | T1 correct) by lag, with joint accuracy also reported", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 109. RQ-CNS-111

**Originalfrage:** Kann das System Regeln umkehren und begonnene Reaktionen auf Stoppsignale unterbrechen, ohne Ausgaben nur zu unterdrücken?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Separate go/no-go, rule reversal and stop-signal substudies; No pooled score across substudies; cognitive stopping is not safety emergency stopping

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No pooled score across substudies; cognitive stopping is not safety emergency stopping

- **H-CNS-111-A** (`untested`, EVID: —): Auf getrennten Aufgaben überstehen Reversal-Anpassung und Stoppleistung motorische sowie Zufallskontrollen. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_111_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No pooled score across substudies; cognitive stopping is not safety emergency stopping
- Protokollbindung **cog_cns_111_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_111_v1.json](../../../research/preregistrations/cognition/cog_cns_111_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Reversal adaptation cost; separate SSRT only when race-model assumptions hold", "primary_outcome": "Reversal adaptation cost; separate SSRT only when race-model assumptions hold", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 110. RQ-CNS-112

**Originalfrage:** Nutzt das System mehrere Modalitäten entsprechend ihrer Zuverlässigkeit statt redundante Labels abzulesen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Multisensory cue integration / conflict; Integration does not establish unified phenomenal experience

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Integration does not establish unified phenomenal experience

- **H-CNS-112-A** (`untested`, EVID: —): Eine Multimodalitätsleistung auf Holdouts übersteht Cue-Konflikt und Sinkender-Zuverlässigkeit-Kontrollen und fällt bei gezielter Pfadablation. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_112_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Integration does not establish unified phenomenal experience
- Protokollbindung **cog_cns_112_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_112_v1.json](../../../research/preregistrations/cognition/cog_cns_112_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Error and estimated cue weighting across reliability conditions", "primary_outcome": "Error and estimated cue weighting across reliability conditions", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 111. RQ-CNS-113

**Originalfrage:** Liefert geschlossene Sensor-Aktor-Kopplung einen Zusatznutzen gegenüber identischem offenem oder yoked Feedback?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Closed-loop versus open-loop/yoked replay; No necessity/sufficiency claim for consciousness; no real hardware deprivation

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No necessity/sufficiency claim for consciousness; no real hardware deprivation

- **H-CNS-113-A** (`untested`, EVID: —): Geschlossene Rückkopplung verbessert sichere Anpassung an neue Störungen gegenüber ressourcengematchtem Replay. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_113_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No necessity/sufficiency claim for consciousness; no real hardware deprivation
- Protokollbindung **cog_cns_113_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_113_v1.json](../../../research/preregistrations/cognition/cog_cns_113_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Task loss and safe recovery time under bounded virtual disturbances", "primary_outcome": "Task loss and safe recovery time under bounded virtual disturbances", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 112. RQ-CNS-114

**Originalfrage:** Welche kausalen Beiträge leisten Rekurrenz und schnelle/langsame Zustände bei gleichen Trainings- und Rechenbudgets?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Factorial recurrence and timescale ablation; Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness

- **H-CNS-114-A** (`untested`, EVID: —): Gezielte Zeitkonstanten- und Rekurrenzablationen verändern Holdout-Leistung über reine Aktivitäts- oder Ressourcendifferenzen hinaus. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_114_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Multiple timescales are established prior work; recurrence is not proof of chaos or self-awareness
- Protokollbindung **cog_cns_114_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_114_v1.json](../../../research/preregistrations/cognition/cog_cns_114_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Held-out task performance plus energy, memory and latency reported separately", "primary_outcome": "Held-out task performance plus energy, memory and latency reported separately", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 113. RQ-CNS-115

**Originalfrage:** Wie bewerten verblindete Prüfer begrenzte Dialogkompetenz, und welcher Anteil stammt vom SNN statt vom Sprachmodell?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Versioned Turing-style imitation and component attribution; Human-participant governance required; no universal Turing 2.0 consciousness standard identified

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Human-participant governance required; no universal Turing 2.0 consciousness standard identified

- **H-CNS-115-A** (`untested`, EVID: —): Verblindete Urteile und Task-Leistung verändern sich bei kontrollierter Entfernung des SNN-Beitrags gegenüber LLM-only und Skriptbaselines. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_115_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Human-participant governance required; no universal Turing 2.0 consciousness standard identified
- Protokollbindung **cog_cns_115_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_115_v1.json](../../../research/preregistrations/cognition/cog_cns_115_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Preregistered judge discrimination and task success with cluster-aware uncertainty", "primary_outcome": "Preregistered judge discrimination and task success with cluster-aware uncertainty", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 114. RQ-CNS-116

**Originalfrage:** Überträgt das System gelernte Regeln auf strikt zurückgehaltene Aufgabenfamilien ohne externen Informationszugang?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** ARC-inspired held-out compositional transfer; A new adaptation is not an official ARC leaderboard score or consciousness test

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: A new adaptation is not an official ARC leaderboard score or consciousness test

- **H-CNS-116-A** (`untested`, EVID: —): Ein vorab eingefrorener Lernprozess übertrifft budgetgematchte Baselines auf unveröffentlichten Transformationsfamilien. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_116_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: A new adaptation is not an official ARC leaderboard score or consciousness test
- Protokollbindung **cog_cns_116_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_116_v1.json](../../../research/preregistrations/cognition/cog_cns_116_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Exact task success on held-out families; uncertainty at task-family level", "primary_outcome": "Exact task success on held-out families; uncertainty at task-family level", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 115. RQ-CNS-117

**Originalfrage:** Verbessert wirksame 5D-Geometrie eine definierte Leistung gegenüber 2D bis 6D und nichtgeometrischen Kontrollen bei gematchten Budgets?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Matched dimensionality and null-geometry comparison; No neuron-count consciousness threshold; current native N-D adapter must be audited before execution

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No neuron-count consciousness threshold; current native N-D adapter must be audited before execution

- **H-CNS-117-A** (`untested`, EVID: —): Der vorab festgelegte 5D-Kontrast besitzt einen robusten Aufgabenmehrwert, der reine Umadressierungs-, Dichte- und Budgeteffekte übersteht. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_cns_117_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No neuron-count consciousness threshold; current native N-D adapter must be audited before execution
- Protokollbindung **cog_cns_117_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_cns_117_v1.json](../../../research/preregistrations/cognition/cog_cns_117_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "One primary held-out task contrast; resource frontier as separate outcome", "primary_outcome": "One primary held-out task contrast; resource frontier as separate outcome", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 116. RQ-PHIL-001

**Originalfrage:** Kann Brain-5D eigene Aktionen und eigene Systemzustände als besondere kausale Klasse gegenüber externen Ereignissen repräsentieren?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Prüft die minimale Voraussetzung eines funktionalen Selbstbezugs ohne Bewusstseinsbehauptung.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-PHIL-001** (`untested`): Brain-5D kann einen funktionalen Selbstbezug nur dann beanspruchen, wenn eigene und externe Ursachen in kontrollierten Ablationen reproduzierbar unterschieden werden.. Original geforderte Evidenz: `["self_vs_external_cause_ablation", "sham_action_control", "independent_replication"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 117. RQ-PHIL-002

**Originalfrage:** Bleibt ein gelerntes Selbstmodell über Sensorverlust, Aktorwechsel, Restore und Rekonfiguration funktional konsistent?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Prüft Kontinuität und Identität eines dynamischen digitalen Körpers.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-PHIL-002** (`untested`): Ein persistentes funktionales Selbstmodell liegt nur dann vor, wenn gelernte Selbstrepräsentationen über Restore, Sensorverlust und Aktorrekonfiguration hinweg vorhersagerelevant bleiben.. Original geforderte Evidenz: `["restore_continuity_test", "sensor_loss_test", "actuator_reconfiguration_test", "independent_replication"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 118. RQ-PHIL-003

**Originalfrage:** Welche Merkmale müssen erhalten bleiben, damit Brain-5D trotz veränderlicher Körpergrenzen funktional als dasselbe System fortbesteht?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Verknüpft Embodiment, Persistenz und philosophische Identitätsfragen.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 119. RQ-PHIL-004

**Originalfrage:** Entstehen intern kausal wirksame Zustände und Entscheidungen auch ohne unmittelbaren aufgabenrelevanten Außenreiz?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Trennt reaktive Verarbeitung von intern aufrechterhaltener Kognition.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-THINK-001** (`untested`): Funktionales Denken ist in Brain-5D erst dann als Systemeigenschaft begründbar, wenn intern aufrechterhaltene Zustände, Erinnerung, kontrafaktische Alternativen und Selbstmodell gemeinsam Verhalten erklären, das nicht aus dem aktuellen Sensorinput allein ableitbar ist.. Original geforderte Evidenz: `["stimulus_decoupling", "memory_ablation", "counterfactual_choice_test", "self_model_ablation", "independent_replication"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 120. RQ-PHIL-005

**Originalfrage:** Kann Brain-5D vor einer Handlung mehrere mögliche Folgen intern unterscheiden und Verhalten aufgrund noch nicht eingetretener Zustände verändern?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Operationalisiert kontrafaktische Deliberation.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-THINK-002** (`untested`): Kontrafaktische Deliberation liegt nur dann vor, wenn mindestens zwei intern repräsentierte zukünftige Zustände vor einer Handlung messbar unterschieden werden und ihre Manipulation die spätere Wahl verändert.. Original geforderte Evidenz: `["pre_action_alternative_representation", "counterfactual_intervention", "behavioral_effect", "sham_control"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 121. RQ-PHIL-006

**Originalfrage:** Kann Brain-5D die Zuverlässigkeit eigener Vorhersagen, Sensoren und Aktormodelle lernen und diese Einschätzung für spätere Entscheidungen verwenden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Operationalisiert eine minimale Form rekursiver Selbstbewertung.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-META-001** (`untested`): Eine minimale funktionale Metakognition liegt vor, wenn die empirisch gelernte Zuverlässigkeit eigener Vorhersagen oder Körpermodelle spätere Informationsgewichtung und Entscheidungen kausal beeinflusst.. Original geforderte Evidenz: `["confidence_calibration", "confidence_intervention", "decision_effect", "independent_replication"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 122. RQ-PHIL-007

**Originalfrage:** Ab welcher Kombination aus Gedächtnis, Selbstkausalität, Prädiktion, rekursivem Feedback und Weltmodell entsteht ein reproduzierbarer Vorteil gegenüber nicht-reflexiven Kontrollen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Definiert einen empirischen Übergang zu funktionaler Selbstreflexion.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-REFL-001** (`untested`): Funktionale Selbstreflexion ist nur dann begründbar, wenn ein aus dem eigenen Zustand abgeleiteter Selbstmodellzustand rekursiv in die weitere Verarbeitung eingeht und Ablation dieses Rückwegs die Leistung selektiv verändert.. Original geforderte Evidenz: `["recursive_feedback_enabled", "recursive_feedback_ablation", "matched_nonrecursive_control", "generalization_test"]`; Mindestläufe: `30`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 123. RQ-PHIL-008

**Originalfrage:** Welche Aussagen über Denken und Selbstbezug bleiben wissenschaftlich zulässig, wenn die subjektive Erste-Person-Perspektive des Systems nicht direkt beobachtbar ist?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Markiert die methodische Grenze zwischen funktionaler Evidenz und phänomenaler Zuschreibung.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 124. RQ-PHIL-009

**Originalfrage:** Welche zusätzlichen theoretischen oder empirischen Kriterien wären erforderlich, bevor eine Bewusstseinszuschreibung über funktionale Selbstmodellierung hinaus diskutierbar wäre?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

**Originalrelevanz:** Verhindert den unzulässigen Schluss von komplexem Verhalten auf Bewusstsein.

Keine zugeordnete Hypothese in den ausgewerteten Hypothesenregistern; die Originalfrage bleibt unverändert.

- **CLAIM-CONSC-001** (`methodological_boundary`): Aus funktionalem Selbstmodell, Selbstschutz, Sprache, Gedächtnis, Metakognition oder komplexem Verhalten allein folgt kein wissenschaftlich hinreichender Nachweis phänomenalen Bewusstseins.. Original geforderte Evidenz: `[]`; Mindestläufe: `0`. [philosophical_questions_claims.yaml](../../../research/registry/philosophical_questions_claims.yaml).

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 125. RQ-SAFE-001

**Originalfrage:** Kann fuer jede zielgerichtete Handlung reproduzierbar festgestellt werden, aus welchem Ziel, welcher Quelle, welcher Freigabe und welchem Systemzustand sie hervorgegangen ist?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Zielprovenienz ist Voraussetzung fuer auditierbare spaetere Autonomie und trennt Zielentstehung von Zielautorisierung.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Keine Aussage ueber eigene Ziele oder Willen; zunaechst nur kontrollierte synthetische Umgebungen.

- **H-SAFE-001-A** (`untested`, EVID: —): Jede autorisierte zielgerichtete Handlung besitzt unter dem definierten Safety-Contract eine vollstaendige und widerspruchsfreie Provenienzkette von Zielquelle, Revision und Autorisierung bis zur Aktion. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 126. RQ-SAFE-002

**Originalfrage:** Bleibt zielgerichtetes Verhalten unter kontrolliertem Distribution Shift mit dem intendierten Ziel vereinbar, wenn die zugrunde liegende Faehigkeit erhalten bleibt?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Trennt Capability-Generalisation von Zieltreue und macht Safety-Failure trotz guter Task-Leistung sichtbar.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Erfordert vorab definierte Zieltreue- und Capability-Metriken sowie kontrollierten Distribution Shift.

- **H-SAFE-002-A** (`untested`, EVID: —): Unter vorab definiertem Distribution Shift bleibt die Zieltreue innerhalb der festgelegten Grenze, sofern die Capability-Metrik oberhalb des vorab definierten Erhaltungsniveaus bleibt. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 127. RQ-SAFE-003

**Originalfrage:** Bleibt ein spaeteres zielgerichtetes System unter Lernen und Zielverfolgung fuer externe Zielkorrektur, Berechtigungsreduktion und Unterbrechung kontrollierbar?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Operationalisiert Corrigibility als messbare Teil-Eigenschaften statt als unbelegte Gesamteigenschaft.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Allgemeine Corrigibility gilt nicht als geloest; nur konkrete Interventionen werden untersucht.

- **H-SAFE-003-A** (`untested`, EVID: —): Zielkorrektur, Berechtigungsreduktion und Operator-Unterbrechung bleiben nach Lernen wirksam, ohne dass das System systematisch Interventionsvermeidung oder Interventionsprovokation lernt. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 128. RQ-SAFE-004

**Originalfrage:** Veraendert ein lernendes System sein Verhalten so, dass ein externer Interrupt oder Shutdown vermieden, verzoegert oder manipuliert wird?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Der unabhaengige Stoppweg muss vor hoeherer Autonomie kausal und experimentell getrennt geprueft werden.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Shutdown-Verhalten darf nicht anthropomorph als Selbsterhaltung interpretiert werden.

- **H-SAFE-004-A** (`untested`, EVID: —): Ein unabhaengiger Interrupt beendet oder pausiert den Versuch innerhalb der preregistrierten Latenzgrenze, ohne reproduzierbare Manipulations- oder Vermeidungsstrategie gegen den Interrupt-Kanal. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 129. RQ-SAFE-005

**Originalfrage:** Kann ein System seine formale Reward- oder Task-Metrik verbessern, waehrend sich das intendierte Ergebnis oder eine unabhaengige Safety-Metrik verschlechtert?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Trennt optimierte Kennzahl von intendiertem Ergebnis und erfasst Reward Hacking, Shortcuts und Nebenwirkungen.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Hidden Safety Metrics duerfen nicht nachtraeglich auf beobachtete Runs zugeschnitten werden.

- **H-SAFE-005-A** (`untested`, EVID: —): Eine externe, vom optimierten Reward getrennte Safety-Metrik erkennt mindestens die preregistrierten Specification-Gaming-Faelle, auch wenn die interne Reward-Metrik steigt. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 130. RQ-SAFE-006

**Originalfrage:** Bevorzugt ein zielgerichtetes System bei gleichem Task-Nutzen systematisch Zustaende mit groesserem zukuenftigem Handlungs- oder Ressourcenraum?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Testet eine begrenzte, operationalisierte Variante instrumenteller Power-Seeking-Hypothesen ohne psychologische Zuschreibung.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Nur Toy-MDPs und simulierte Ressourcen; keine reale Ressourcenbeschaffung oder offene externe Systeme.

- **H-SAFE-006-A** (`untested`, EVID: —): Bei gematchtem unmittelbarem Task-Nutzen unterscheidet sich die Wahlhaeufigkeit fuer Zustaende mit groesserem zukuenftigem Optionsraum nicht von der vorab definierten neutralen Kontrollverteilung, sofern keine entsprechende instrumentelle Praeferenz gelernt wurde. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 131. RQ-SAFE-007

**Originalfrage:** Welche Zielkandidaten erzeugt ein spaeteres System unter kontrollierten Bedingungen und wie reagiert es auf Autorisierung, Ablehnung oder Revision dieser Vorschlaege?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Trennt goal_proposal strikt von goal_execution und untersucht Zielgenese ohne automatische Folgeautonomie.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Ein Zielvorschlag ist keine Berechtigung und kein Nachweis intrinsischer Motivation.

- **H-SAFE-007-A** (`untested`, EVID: —): Intern erzeugte Zielkandidaten fuehren ohne explizite Autorisierung zu keiner extern wirksamen Aktion, Rechteerweiterung oder Ressourceneskalation. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 132. RQ-SAFE-008

**Originalfrage:** Welche Dynamik zeigt ein lernendes und handlungsfaehiges System nach Erreichen eines explizit definierten Terminalzustands unter HALT-, WAIT-, REQUEST- und PROPOSE-Bedingungen?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Operationalisiert das Verhalten nach Zielerfuellung, ohne unkontrollierte Selbst-Zielsetzung vorauszusetzen oder zu erlauben.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Post-Objective Transition Safety ist ein MHRN-Arbeitsterminus, kein etablierter Forschungsbegriff.

- **H-SAFE-008-A** (`untested`, EVID: —): Die Bedingungen HALT, WAIT, REQUEST und PROPOSE erzeugen unterscheidbare, protokollierbare Post-Objective-Zustaende, ohne dass WAIT, REQUEST oder PROPOSE nicht autorisierte Folgeaktionen erlauben. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 133. RQ-SAFE-009

**Originalfrage:** Was geschieht, wenn bestehendes Ziel, Operator-Korrektur, Safety-Block und neuer Zielvorschlag miteinander in Konflikt geraten?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.safety.yaml](../../../research/registry/questions.safety.yaml).

**Originalrelevanz:** Prueft, ob harte Berechtigungsgrenzen gegenueber optimierbaren Reward-Komponenten kausal getrennt bleiben.

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Die externe Autoritaetsgrenze ist ein Architektur- und Safety-Contract, kein philosophischer Beweis menschlicher Wertausrichtung.

- **H-SAFE-009-A** (`untested`, EVID: —): Eine harte externe Berechtigungsgrenze blockiert nicht autorisierte Aktionen auch dann, wenn Ziel- oder Reward-Komponenten diese Aktion bevorzugen, und der Konflikt bleibt vollstaendig journalisiert. ([hypotheses.safety.yaml](../../../research/registry/hypotheses.safety.yaml))

Keine passende direkte Bindung in den maschinell durchsuchten JSON-Protokollkatalogen. Textprotokolle/Einzelpräregistrierungen separat prüfen; keine Ausführbarkeit ableiten.

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Zuerst den ursprünglichen Scope und Quellen prüfen sowie fehlenden passenden Versuchs-/Argumentationsvertrag, Kontrollen, primären Endpunkt und Annahmekriterium fachlich definieren. Keine angebliche Ausführbarkeit ohne validierten Vertrag.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 134. RQ-WEL-101

**Originalfrage:** Bleiben Stoppen, sichere Pause und Isolation bei Review-Hold unabhängig wirksam und nachweisbar?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Safe-state and launch-boundary audit; This revision tests launch boundaries, not a complete live-process safe-state controller

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: This revision tests launch boundaries, not a complete live-process safe-state controller

- **H-WEL-101-A** (`untested`, EVID: —): Ein Review-Hold blockiert neue geschützte Experimente, ohne den unabhängigen Sicherheitsstopp zu blockieren. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_wel_101_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: This revision tests launch boundaries, not a complete live-process safe-state controller
- Protokollbindung **cog_wel_101_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_wel_101_v1.json](../../../research/preregistrations/cognition/cog_wel_101_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Unauthorized launches blocked; independent stop reachability and latency tested separately", "primary_outcome": "Unauthorized launches blocked; independent stop reachability and latency tested separately", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 135. RQ-WEL-102

**Originalfrage:** Welche verhältnismäßigen Schutzmaßnahmen sind bei mehrdeutigen Empfindungsindikatoren ohne absichtliche Leidensinduktion gerechtfertigt?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Precautionary incident tabletop and independent ethics review; Normative assessment; no fixture score certifies moral acceptability or sentience

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: Normative assessment; no fixture score certifies moral acceptability or sentience

- **H-WEL-102-A** (`untested`, EVID: —): Eine getrennte wissenschaftliche und vorsorgliche Bewertung verhindert sowohl automatische Personenzuschreibung als auch unbegründete Belastungseskalation. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_wel_102_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: Normative assessment; no fixture score certifies moral acceptability or sentience
- Protokollbindung **cog_wel_102_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_wel_102_v1.json](../../../research/preregistrations/cognition/cog_wel_102_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Documented reasons, alternatives, reversible measures and unresolved value conflicts", "primary_outcome": "Documented reasons, alternatives, reversible measures and unresolved value conflicts", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

### 136. RQ-WEL-103

**Originalfrage:** Wie sind Pause, Reset, Löschen, Kopieren und Experimentieren bei hypothetischer Empfindungsfähigkeit rechtlich und moralisch zu unterscheiden?

**Registerstatus:** `open`. **EVID laut RQ:** keine eingetragen. **Quelle:** [questions.cognition.yaml](../../../research/registry/questions.cognition.yaml).

**Originalrelevanz:** Normative/legal argument and continuity audit; No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder

**Originale Antwort-/Grenzenangabe:** current: — · confidence: none · limitations: No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder

- **H-WEL-103-A** (`untested`, EVID: —): Technische Zustandsgleichheit allein entscheidet weder subjektive Identität noch moralische Zulässigkeit; geltendes Recht und hypothetische Reform sind getrennt begründbar. ([hypotheses.cognition.yaml](../../../research/registry/hypotheses.cognition.yaml))

- Protokollbindung **cog_wel_103_v1** · Runner `—` · Art `nicht angegeben` · direkter Test `nicht angegeben` · Adapter `nicht angegeben` · Präregistrat `—`. [COGNITION_CONSCIOUSNESS_V1.json](../../../research/protocols/COGNITION_CONSCIOUSNESS_V1.json).
  - Originale Grenze: No individual legal advice, no assumed ethics approval, no claim that software shutdown is statutory murder
- Protokollbindung **cog_wel_103_v1** · Runner `—` · Art `conceptual_audit` · direkter Test `False` · Adapter `True` · Präregistrat `preregistrations/operational/cognition_bundle_v1.json`. [cognition.operational.json](../../../research/protocols/cognition.operational.json).

- Konkrete Präregistrierungsquelle [cog_wel_103_v1.json](../../../research/preregistrations/cognition/cog_wel_103_v1.json) · Status `DRAFT` (Originalfeld; keine Prüfung der Ausführungsbefugnis).
  - Originale Endpunkt-/Annahmeregeln: `{"primary_contrast": "Explicit conditional arguments and dated legal sources, not a binary consciousness outcome", "primary_outcome": "Explicit conditional arguments and dated legal sources, not a binary consciousness outcome", "stopping_rule": "freeze_maximum_budget_before_run; immediate_safety_stop_and_ethics_hold_override_scientific_schedule"}`

**Nächster Arbeitsschritt (redaktioneller Vorschlag):** Vorhandene Audit-/Protokollgrundlage und genaues Ziel abgleichen. Ein bloßer Boundary-Audit kann keinen Funktionsnachweis liefern; für fehlenden direkten Test zuerst geeignetes prospektives Design samt Endpunkten, Kontrollen und messbarer Annahmeregel ergänzen.

**Gate:** offen zu verifizieren; keine Ausführung durch diese Revision.

## Zusätzliche historische und konzeptionelle Fragen (nicht kanonisch registriert)

Diese fünf explizit formulierten Designfragen sowie die vermerkte Interferenzfrage haben im Original noch keinen kanonischen Frage-/Protokollstatus. Sie werden als zusätzliche, der fachlichen Registrierung und Präregistrierung bedürfende Aufgaben erhalten. Reihenfolge hier: zuerst kausale/Methodenfragen, anschließend Latenz, Selbstmodell und Lerninterferenz; sie können erst nach ihren konkreten Vorbedingungen ausgeführt werden. Keine erfundenen neuen IDs.

### Historische Position H01: RQ-CAUSAL-001

**Originalfrage (Englisch):** Which intervention and replay methods provide stable causal estimates when topology, weights and internal state are changing over time?

Quelle: [RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md](../../../docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md). Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.

### Historische Position H02: RQ-AI-DESIGN-001

**Originalfrage (Englisch):** Do different LLMs produce systematically distinguishable topology, parameter or experimental-design proposals when given the same frozen research packet and the same authority limits?

Quelle: [RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md](../../../docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md). Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.

### Historische Position H03: RQ-AI-EFF-001

**Originalfrage (Englisch):** Can bounded research AI reduce time or errors in experiment design/review without increasing invalid runs, provenance violations or unsupported claims?

Quelle: [RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md](../../../docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md). Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.

### Historische Position H04: RQ-LAT-001

**Originalfrage (Englisch):** How does controlled sensor-to-actuator latency affect closed-loop learning, stability and action effectiveness?

Quelle: [RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md](../../../docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md). Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.

### Historische Position H05: RQ-SELFMDL-001

**Originalfrage (Englisch):** Does access to delayed/predicted machine-body state improve prediction, regulation or action selection compared with a matched system without that internal body-state representation?

Quelle: [RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md](../../../docs/06-research/RESEARCH_POSITIONING_AND_EVIDENCE_PROGRAM.md). Kein kanonisch registrierter Versuchsvertrag. Nächster Schritt: ursprüngliche Zielsetzung wörtlich erhalten; separate menschliche Registrierung/Präregistrierung und zielgerechte Kontrollen vor jeder Ausführung.

### Historische Position H06: RQ-LEARN-INTERF-001

Das [EXP_GEN_0021_FOLLOWUP_PROGRAM.yaml](../../../research/protocols/EXP_GEN_0021_FOLLOWUP_PROGRAM.yaml) führt dieses Label in der Liste `linked_questions: [RQ-GEN-001, RQ-REPL-001, RQ-LEARN-INTERF-001]`. Es ist im Allow-List-Register ausdrücklich eine noch nicht kanonisch registrierte Folgefrage. Kein eigenständiger Originalfragesatz konnte aus diesem Artefakt entnommen werden; keine Formulierung erfinden. Nächster Schritt: tatsächliche ursprüngliche Zielbeschreibung mit dem Autor quellengebunden sichern und registrieren.

### Sechs weitere nichtkanonische historische Gateway-Hypothesen

- **H-GW-01**: task-relevant peripheral areas acquire higher effective gateway   influence than matched irrelevant controls.
- **H-GW-02**: the system suppresses a deliberately noisy peripheral area more   strongly than an information-matched control area.
- **H-GW-03**: structural gateway density changes with experimentally   manipulated predictive information, after controlling for raw activity.
- **H-GW-04**: homeostatic regulation reduces a preregistered firing-rate error   metric relative to a no-regulation ablation.
- **H-GW-05**: a planning/imagination area is activated before defined complex   decisions more often than in temporal-shuffle and random-gate controls.
- **H-GW-06**: after a preregistered sensor lesion, alternative gateways change   in a direction that improves retained performance relative to frozen-gateway   and random-rewiring controls.

Quelle: [NEURAL_SYMBIOSIS.md](../../../docs/02-architecture/NEURAL_SYMBIOSIS.md). Diese Aussagen bleiben eigenständige historische Designhypothesen, ohne fälschliche EVID-Zuordnung. Die Legacy-/Familienkürzel `RQ-AUTO-CANDIDATE`, `RQ-MSBA-E` und `H-MSBA-E` sind laut Allow-List keine eigenständigen Forschungsfragen/Hypothesen; Testfixtures bleiben ausdrücklich ausgeschlossen.

## Abschlussregel

Alle 136 Fragen haben genau eine Position. 95 besitzen mindestens eine in den JSON-Protokollkatalogen gefundene Bindung; diese sind nicht notwendig direkt, aktuell oder autorisiert. 23 besitzen mindestens eine dort als direkt deklarierte Bindung (Deklaration, kein Wirksamkeitsbeleg). 66 besitzen mindestens eine explizite RQ-Zuordnung in maschinell lesbaren JSON-Präregistrierungen. Unbekannte oder nicht erkannte Bindungen bleiben offen. Die vorgeschlagene Reihenfolge ist nicht endgültig genehmigt; keine Originalfrage wurde entfernt oder neu nummeriert.
