# MHRN – verbleibende Kataloglücken und Abschlussfolge (01.01.2027)

Status: 90/110 unterschiedliche registrierte Protokolle lokal gültig abgeschlossen, davon 42 Funktions-/Technikprotokolle (1206 Arme einschließlich Stage 6) und 48 Methodenprüfungen (342 Zeilen, keine empirische Evidenz). Der Abgleich verwendet gültige abgeschlossene EXP-LOCAL-Manifeste mit registrierter Protokoll-ID sowie die sieben im separaten Stage-6-DATA-Export belegten IDs. V82b/V84 sind zusätzliche reproduzierte Forschungsversuche, keine zusätzlichen Katalog-IDs. Kein unabhängiges Peer-Review und keine EVID-Freigabe.

## Reihenfolge ohne Überschreiben des bisherigen Forschungsstands

1. Historische Science-ALL-Langzeitdiagnostik EXP-LOCAL-LEGACY-SUITE100000-20270101 (100000 Ticks, Seeds 42/43/44) bei mindestens 5,2 GiB freiem physischem RAM und gesunden Gates einmal ausführen. Vergleich ausschließlich gemeinsamer Arme zu EXP-GEN-0028/-0033/-0033-R1; kein exakter Nachbau des damaligen dirty source. Kein zusätzlicher Katalog-ID.
2. Nach Freigabe der Entwicklungsphase die zwei konkreten Ausführungsfehler in isoliertem Branch korrigieren. EVAL-002: vorhandener getesteter Paketgrößen-Patch, vollständige 50 Roharme/statistische Werte unverändert, kompakte KI-Paketvorschau 350748 B statt Überschreitung der 1-MB-Grenze; Originalmanifest bleibt ungültig. EVAL-003: Brian2-Import im Hauptthread eines isolierten Kindprozesses, statt eines globalen Signal-Patches; Fehlerfälle und originale Rohdaten getrennt prüfen. Erst nach Regression, Gate und realem Wiederholungslauf neue gültige IDs zählen.
3. Sechs fehlende funktionale Adapter aufbauen (siehe unten). Vor Festlegung von Hypothesen und Auswertung die vorhandenen Verträge lesen, messbare Zielgrößen, Kontrollen, identische Budgets und Referenzdaten festschreiben. Vier dazugehörige Gap-Audits erst gemäß tatsächlichem Adapterzustand bewerten. Nicht durch eine bloße Umdeklaration gültig machen.
4. Acht formelle Protokolle einzeln gegen den aktuellen eingefrorenen Plan prüfen und die nötigen Freigaben einholen. Unabhängige Replikation erfordert tatsächlich unabhängige Durchführung; interne Wiederholung nicht so bezeichnen. Formelle Gateway-Läufe benötigen Human Review und separate Ausführungsfreigabe. Alte MSBA-Konfigurationen nicht als neue zusätzliche Kontrollen ausgeben.
5. Erst danach weitere Lernhypothesen priorisieren: unabhängige Trainings-/Testmuster, ausgewogene AND/OR/XOR, stabile falsche Outputs als Fehler, no-learning und shuffled reward Kontrollen, Vergleich etablierter SNN-Referenzen. V82b/V84 liefern den begrenzten Nachweis assoziativer Abrufleistung; 50 Prozent Überlappung bleibt offen. Kein Ergebnis aus dem Plan vorwegnehmen.

## Die 20 noch nicht gültig abgeschlossenen Protokoll-IDs

Fehler (2):
- native_association_holdout_v1 (RQ-EVAL-002)
- brian2_single_neuron_v1 (RQ-EVAL-003)

Adapter fehlen (6):
- connectome_reference_replication_v1 (RQ-CONN-001)
- embodied_mapping_learning_v1 (RQ-EMB-003)
- embodied_efference_copy_v1 (RQ-EMB-007)
- embodied_morphology_transfer_v1 (RQ-EMB-008)
- embodied_homeostasis_v1 (RQ-REG-002): dokumentierte Modulationsgleichung, gekoppelte Zustands-/Aktions-/Lernregel; modellierter Aufwand ist keine Hardwareenergie.
- embodied_sensor_compensation_v1 (RQ-MSBA-E05): mindestens zwei informative Modalitäten, gleiches Budget, aktivitätsangepasste Kontrollen mit zerstörter Information.

Geschützte Lückenprüfungen (4, keine zusätzlichen empirischen Experimente):
- connectome_reference_gap_audit_v1
- embodied_mapping_learning_gap_audit_v1
- embodied_efference_copy_gap_audit_v1
- embodied_morphology_transfer_gap_audit_v1

Formelle Protokolle (8):
- gateway_plastic_functional_r1
- gateway_rq_programme_r1
- independent_replication_v1
- sustained_activity_stability_v2
- learning_generalization_v1
- msba_energy_efficiency_v1
- msba_resource_allocation_v1
- msba_modality_compensation_v1

Abgleich: 110 registrierte IDs, 90 gültige lokale IDs, 20 offen. 419 Archividentitäten bereits separat mit Originalmanifesten abgeglichen; nicht alle sind reproduzierbare Experimente. Alle bisher gültigen, fehlgeschlagenen und gesperrten Ergebnisse bleiben erhalten. Dies ist ein Plan, keine Quellcodeänderung oder neue Evidenz.