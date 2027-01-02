# MHRN – Umsetzungs- und Abnahmeplan
Revision 01.01.2027, 22:07 MEZ. Ergänzt den unveränderten Verbesserungskatalog um konkrete Definition of Done je Position. Alle 79 Positionen bleiben offen, sofern Abnahmebeleg nicht vorliegt. Aufwand in **Personentagen als grobe Planungsspanne**, keine Zusage; empirische Unsicherheit, unabhängige Review- und GPU-Wartezeiten nicht enthalten. Vor Umsetzung konkrete Teilaufgaben und Arbeitsaufwand anhand vorhandener Implementierung neu schätzen.

Rollen: **E** Engineering (Dot/Thomas, lokale Implementierung); **S** wissenschaftliche Planung/Auswertung (Dot unterstützt, Thomas entscheidet); **H** Hardware/Run-Betrieb (lokaler PC, Thomas autorisiert); **T** Thomas als Autor/Release Owner; **X** unabhängige externe Forschende, nicht bereits beauftragt. Keine Annahme mehrerer verfügbarer Vollzeitentwickler.

## Gemeinsame Definition of Done und Stop-Regeln für jedes Item
- Beleg: Arbeits-ID, Source SHA, tatsächlicher Test/Artefakt, Reproduktionsweg, dokumentierte Einschränkung, Status und Review. Implementierung ≠ Softwaretest ≠ DATA ≠ EVID. Neuer Versuch vorab eingefroren; kein Erfolgskriterium nach Dateneinsicht verschieben.
- Blockiert bei fehlendem Input, nicht vorhandenem Backend, Berechtigung, ungeklärter Lizenz, Gate rot, nicht prüfbarer Messkette oder nicht passender Hardware. Kein Testfail als "erledigt" verbuchen. Stop bei Ressourcenlimit, invalidem Lauf, Sicherheitsabweichung oder ungeklärter Paritätsabweichung. Nach zwei diagnostisch erfolglosen Implementierungsansätzen Review der Hypothese/Ressourcen; fehlende externe Hilfe als Blocker statt endloser Wiederholung. Gute negative DATA sind *erledigte Messung*, nicht erfüllter positiver Claim.
- Abhängigkeit ist sachliche Reihenfolge, keine künstliche Sperre für parallele Dokumentation. Bereiche können vorbereitet werden, aber kein neuer Vergleichslauf vor integrierter/prüfbarer Oberfläche/Backend. RQ/H/Claim-Status separat.
- C03 User-Schwellen genau übernehmen: 110-Gate-Beispiel muss auf ursprünglicher fixierter Spezifikation nachgewiesen werden; aktuelle erweiterte 149/181-Varianten separately. Gleitkomma-Bitparität nur bei demselben arithmetischen Vertrag, sonst gesonderte vorab deklarierte numerische Referenz (kein Ersetzen der exact requirement). D01 Learning-Off-Schwellwert strenger als balanced chance; keine nachträgliche Lockerung. D03 GEN001-V2 ist eigener negativer DATA-Befund; EVID17 wurde wegen EXP-STDP-0001 zurückgezogen und bleibt retired, nicht GEN001-ID.

## Individuelle Abnahme, Aufwand und Abhängigkeiten

### P0 A – Release- und Integrationssicherheit

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| A01 | – | 0.5–2 | E | Alle vier bekannten Regressionen repariert; vollständige lokale Suite und neuer CI-Run ohne unerklärte Fehler, Skips begründet. |
| A02 | A01 | 1–3 | E/S | Generierte Edition reproduzierbar aus Quellen; --write/--check, Referenzledger, Links, eingefrorene Editionen unverändert. |
| A03 | A02 | 0.5–1 | E/S | Strict governance audit PASS; alle neuen Dateien klassifiziert, DATA/EVID unverändert. |
| A04 | A01–A03 | 2–5 | E | Alle verpflichtenden Checks, Python-Matrix und Browser-/Security-Protokoll am exakt selben SHA grün. |
| A05 | A04 | 2–5 | E | Merge-Diff mit vollständiger Dateiliste, keine nicht autorisierten Löschungen, Core/Research-Bestand verifiziert. |
| A06 | A05 | 1–3 | E/T | Reproduzierbare Clean-/Research-Builds, Release-ID/Hashes, Restore-/Rollback-Test und getrennte DATA-Pakete; Freigabe durch T. |

### P0 B – Zentrale Oberfläche und tatsächliche Signalhierarchie

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| B01 | A01 | 2–5 | E | Alle Core/Playground/Alt-Routen und Konfigurationen im maschinenlesbaren Register; kein unbekannter Eintrag, Status + Quelle je Element. |
| B02 | B01,C01 | 3–8 | E | Gemeinsame schema-validierte API; alle verfügbaren Parameter an genau einer Stelle editierbar, Roundtrip ohne Verlust, ungültige Kombinationen abgelehnt. |
| B03 | B02,C03 | 5–12 | E | Reale Graph-Kanten/Einheiten/Parameter stimmen mit Compiler-Receipt überein; sichtbare Trace-Werte aus tatsächlichen Signalen; Änderungs-Roundtrip. |
| B04 | B01 | 3–6 | E | Alle vorhandenen Funktionen erreichbar; Desktop/Tablet/Mobile Navigation, Tastatur, keine verwaiste Route, Migrationstest. |
| B05 | B04 | 2–5 | E/T | Einsteiger durchläuft Tutorial ohne Vorkenntnis, Profi-Funktionen bleiben erreichbar; echte Datenanimation auch bei leerem Zustand korrekt. |
| B06 | I01,I06 | 2–5 | E/S | Karten für alle RQ mit Quelle/Status/Antwort/Grenze; kein falscher EVID-Verweis, alle Links/Filter geprüft. |
| B07 | G02 | 2–5 | E | CPU/RAM/GPU/VRAM/SSD-Ausgabe mit Messzeit/Einheiten, Null/Unavailable statt Fake; unabhängige OS-Abgleichsfixture. |
| B08 | B04,H06 | 1–3 | E | Links zu tatsächlichen Profilen und Git geprüft; Benchmark-Export und Vergleichsrouten per Browser-Test nutzbar. |

### P0 C – Gate-Compiler, CPU/CUDA und Zustand

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| C01 | A01 | 5–12 | E | Gemeinsame versionierte Backend-/Zustandsschnittstelle mit fail-closed Vertrag, unabhängige CPU/CUDA-Adaptertests. |
| C02 | C01 | 3–7 | E | Jeder deklarierte Gate-Typ hat dokumentierte Ein-/Ausgänge, Datentyp, Rundung, Fehlersemantik, Referenz oder explizit unsupported; keine Schein-Unterstützung. |
| C03 | C01,C02 | 5–15 | E/H | G_ADD 1.000 CPU/GPU-Läufe bit-exakt 0 Abweichungen; eingefrorene N2-14-Gate-Sequenz 100/100, eingefrorener 110-Gate-5-Neuronen-Cluster 100/100; Test/Hash/Commit/CPU-Rohoutput committed. Bei 149/181-Gate-Variante eigene Kennung und zusätzliche Parität; nicht als 110 zählen. Engineering Verification, nicht DATA/EVID. |
| C04 | C03,B02 | 5–12 | E/H | Zentrale Konfiguration löst tatsächlich native Runtime-Ausführung aus; Signal-/State-Trace deckt konfigurierte Operationen; Backend-Vertragsfixtures grün. |
| C05 | C01 | 5–15 | E/S | Alle Lern-/Synapsenregeln besitzen versionierte Semantik, Reihenfolge und Grenztests; CPU/CUDA gleich bzw. vorab numerisch begrenzte Abweichung. |
| C06 | C01,C05 | 4–10 | E | Checkpoint/RNG/Queues/Lernen/Metadaten unverändert; Restore-Suffix-Trace und State-Digest in mehreren Modellfamilien; Datenverlusttest. |
| C07 | C01,C06 | 4–10 | E | Strukturmutation ausschließlich über kanonische Barriere, Journal + Undo; reproduzierbarer CSR-Rebuild und Trace nach Resume. |
| C08 | C03,C06,C07 | 5–15 | E/H | FE1–3 vorab definierte physische Daten-/Zeit-/I/O-Parität; lokale RTX3060-Messung mit Rohdaten, keine CPU-Ersatzbehauptung. |

### P0 D – Echte neuronale Lernfunktion

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| D01 | C01,C04,C05,I03 | 5–15 | E/S/H | XOR >90% pro ≥3 Seeds, Learning-Off <50% auf allen Seeds, AND/OR >90%, Random-Labels <60%, alle Seeds/Kontrollen/Fehlerfälle vollständig. DATA erst nach formalem Lauf; EVID nach Review. Balanced chance=50%; strenge <50%-Regel bleibt bis vorab begründeter Revision unverändert. |
| D02 | D01,E02,E03 | 4–12 | E/S | Gleiche vorher definierte Teilmuster-, Overlap- und Sequenz-Splits; 25/50/75% + Controls, Recall/Mehrfachausgaben/Abstention, Holdout getrennt. |
| D03 | D01,I03 | 3–8 | E/S | Positivkontrolle erkennt bekanntes Muster, Zufallsmuster nicht erkannt, Learning-Off kein Effekt, mindestens eine Ursache für 0/480 prospektiv widerlegt oder gestützt. Neues DATA; alter GEN001-V2 unverändert. EVID17 gehört separat zurückgezogenem EXP-STDP-0001, nicht GEN001. |
| D04 | D01,I03,H01 | 5–20 | E/S/H | Mindestens ein etabliertes Task mit gepinntem Dataset/Split, Baselines, Seeds, Lernbudget, primärem Effekt und Falsifikationsschwelle; vollständiges Resultat auch bei Scheitern. Keine garantierte Überlegenheit. |
| D05 | C03,C05,B02 | 5–15 | E/S/H | Präregistrierte matched Comparisons über relevante Modell-/Feedbackkombinationen; fair gleiche Budgets und Seeds, Analyse pro Familie. |
| D06 | D01,D02,I03 | 4–10 | E/S | Native Updates und Datenherkunft nachweisbar; Holdout und Leakage-Prüfung, Fehler-/Credit-Regel- und Forgetting-Ablation, Konfidenzintervalle. |
| D07 | D04,D05,G05,I03 | 3–10 | E/S/H | Auswahl nur vorab definiert auf Validation; Kandidat/Config/Seed frozen, Ressourcenpreflight und einmaliger Holdout; alle Arm-Ergebnisse gesichert. |

### P0 E – Fuzzy-LUT, Komposition und graduelle Dynamik

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| E01 | C02,C04 | 3–8 | E | Analogwerttabelle und Interpolation, Membership/Spike/Probability klar getrennt; Grenzwerte und Roundtrip, CPU-Referenz und native Signalspur. |
| E02 | C05,E01 | 5–15 | E/S | TP/TN/FP/FN je korrekt wirkender Update-Trace inklusive negativen Credits, Confidence/Width separat, No-Learning/Random-Kontrollen und Freeze-Resume. |
| E03 | E02,C07 | 5–15 | E/S | Neue Muster erzeugen nachvollziehbar eigene Referenzen, Wiederholung triggert dokumentierte Promotion; Pruning/Retention/Novelty-Controls. |
| E04 | E03,C06 | 5–12 | E | Einmal gespeicherte Identität per Referenz-DAG, Versions-/GC-Integrität; Restore identisch; einschließlich Index-/Metadatenkosten messen. |
| E05 | E01,E03 | 3–8 | E/S | OOD-/Extrapolation mit Holdout, Reliability/Abstention/Kalibrierung, omission/censor getrennt; keine Label-Leckage. |
| E06 | E01,C04 | 4–10 | E/S | Gain-only/threshold-only/neutral getrennt, bounded clamp; Referenzformel/Signalspuren, klare Einheiten und dokumentierte Wirkung. |
| E07 | C03,E06,G06 | 5–12 | E/S/H | Seeded stochastic/dt- und Präzisionsleiter gegen analytische/Independent Referenz, Spike-Time/Misses und Spannungsfehler getrennt; keine ausgelassenen kausalen Ticks. |

### P1 F – Biophysik und neuronale Architektur

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| F01 | D01,I03 | 5–15 | S/E | Intrinsische vs. externe Reize, Einzel-/Nachbaraktivierung getrennt in vorab definierten Simulationsarmen; Vermehrung/Selbsterhaltung mit gemessenen Kontrollen, keine biologische Generalisierung. |
| F02 | C05,E06 | 5–15 | E/S | Jeder optionale Mechanismus einzeln aus/an mit neutral baseline, messbare Updatewirkung, Kombination mit dokumentierter Reihenfolge. |
| F03 | C01,H03 | 7–20 | E/S | Mindestens je ein bestätigtes Punkt-/Mehrkompartiment-/elektrisches Modell; unabhängige numerische Referenz, Einheiten/Continuous-vs-Event-Vertrag. |
| F04 | C05,C08 | 5–15 | E/H | PAN/Feedback-Semantik eingefroren und echter off/on/open-loop/closed-loop Vergleich, native/Playground-Parität. |
| F05 | D05,I03 | 4–12 | S/E | Kontrollierte matched wiring/dimension arms, gleiche Größe/Kanten/Seed; gemessene Topologiemetriken mit Unsicherheit, keine 5D-Behauptung ohne Vorteil. |
| F06 | E07,H05 | 5–15 | E/S | Reale Daten und Reiz-/Störungsdaten getrennt, feste Seeds/Verteilungen, Recovery/Funktionsverlust und Konfidenz ausgewertet. |
| F07 | C07,F02 | 6–18 | E/S | Jede strukturelle Regel explizit aktiviert/neutral, adversariale Grenzfälle und Restore, Stabilität und Ressourcenmetriken. |

### P1 G – Skalierung, Timing und Speicherhierarchie

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| G01 | C03,G02 | 3–8 | E/H | Vorab definierte Ausführungseinheit und repräsentativer Workload; p50/p95/p99/max, 20-ms-Misses und reale Updates; Zielerreichung separat. |
| G02 | C06 | 2–5 | E/H | Vollständige State/Kanten/Queue/History/Index-Bytes und OS Peak RSS/VRAM/SSD-I/O mit Timestamp und unabhängiger Messung. |
| G03 | G02,C06 | 7–20 | E/H | Working-set VRAM/RAM/SSD gegen Vollspeicher/LRU, wiederhergestellte seltene Ereignisse identisch bzw. vertragstolerant, alle Kosten. |
| G04 | G02,G03 | 2–5 | E/H | Speicherkapazitätsreport mit gespeicherten vs aktiv simulierten Neuronen/Kanten und Messgrenzen, keine hypothetischen Milliarden als erreicht. |
| G05 | C08,G01,G03 | 5–15 | E/H | Vorab freigegebene Größenleiter mit stop on limit, exakt protokollierte Schritte, Kontrollen und Ressourcen; keine erfundene 100k/10M-Messung. |
| G06 | C01,C06 | 4–12 | E | FAST/MEDIUM/SLOW, deterministische tick-basierte Reproduzierbarkeit, no unintended event skipping, parameter/catch-up fixtures. |
| G07 | G01,G05 | 4–12 | E/H | Gleiche Aufgabenqualität und Budget; echte Energie falls messbar, analytische Schätzung separat; compile/warmup/run und single vs multi GPU getrennt. |

### P1 H – Fremdsimulatoren und gemeinsame Benchmarkplattform

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| H01 | B01,C01 | 4–10 | E | Versionsfixierter Capability-Manifest je Backend, Parameter-, Einheiten-, Solver-, Delay-/RNG-Mappings und unsupported-Liste; keine ungetesteten Support-Badges. |
| H02 | H01 | 4–10 | E/H | Bestehende Brian2-Protokolle wiederverwenden, frischer tatsächlich ausgeführter LIF/HH/f-I/Netz/STDP-Referenzrun mit Trace/Einheiten und Repro-Paket. |
| H03 | H01,H02 | 15–45 | E/H | Je Backend eigenständig versionierter installierbarer Adapter, tatsächliche Referenzfixture, Paritätsbericht und eindeutige unsupported-Funktionen; keine pauschale Vollabnahme. |
| H04 | H01,H06 | 10–35 | E/S | Je genannter Vergleichskandidat Quelle/Version/Lizenz/Originaltask oder dokumentierter Blocker; echte benutzbare Referenzadapter soweit verfügbar, kein eigenes Resultat aus Fremdzahlen. |
| H05 | H02,I03 | 5–15 | E/S | STEP/TEMPO kompatible definierte Aufgaben, vorab festgelegte Controls und identischer Budgetrahmen; timing-destroyed und count-baseline, Rohmessungen. |
| H06 | C06,H01 | 4–10 | E | Versioniertes Manifest/Trace-/JSONL-/CSV-Schema inklusive Quellen/Units/IDs/Hash; unabhängiger Parser roundtrip und beschädigte Daten abgelehnt. |
| H07 | H06 | 3–8 | E | Isolation/CLI/API, verifizierter Resource-Limit- und No-Secret-Export-Test; fremde Engine eindeutig markiert; keine ungeprüfte Installation. |
| H08 | H03,H04,H05,H07 | 5–15 | E/S/H | Originalreproduktion belegt vor matched Tests; vergleichbare Daten/Seeds/Hardware, Uncertainty/Toleranzen, öffentlich auswertbares Paket nach Freigabe. |

### P1 I – Experiment-Katalog, Evidenz und methodische Priorisierung

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| I01 | – | 3–8 | S/E | Kompletter Registry-/Archiv-Abgleich, eindeutige IDs und Lauf-/Audit-/Blocked-Status; keine Doppelsummierung. |
| I02 | I01,A04 | 10–35 | E/S/H | Je wirklich fehlender lauffähiger Adapter/Protokoll erst Freeze und Gate, dann lokaler Run mit Originalbeleg; fehlende Implementierung dokumentiert. |
| I03 | – | 1–4 | S/T | Vor jedem Lauf Datum+Commit, Hypothesen-Falsifikationsschwelle, statistische Einheit, Multiplicity, Ausschlüsse, Stopp, Daten/Codehash, Holdout fixiert; prereg validation, keine Änderung nach Einsicht ohne neue Version. |
| I04 | I03 | 2–5 | S/E | Positiv-/Negativ-/Null-/Shuffle-Kontrollen vorab definiert und instrumentiert; fail-closed invalid bei defekter Positivkontrolle. |
| I05 | D04,E02,F02,H05,I03 | 5–15 | S/E/H | A–F Ablation vorab gefroren; gleiches Budget, alle Ergebnisse inkl. null/negativ; kein nachträgliches Schwellenverschieben. |
| I06 | I01,I02 | 5–15 | S/T | Alle RQ erhalten Antwort/Beleg/Scope oder begründet offen; verlinkte Originalbelege und kein mündlich erfundenes Ergebnis. |
| I07 | I06 | 3–8 | S/T | Review-Entscheidung pro Run, Menschen- vs KI-Urteil, 19 bestehende/retired 17 unverändert; nur korrekte EVID-Promotion. |
| I08 | I07,H08 | 4–12 | S/T/X | Mindestens positive und negative Replikationspakete unabhängig installierbar; externe Replikation ausdrücklich durch X mit eigenen Logs, kein garantierter Termin. |

### P2 J – Embodiment, funktionales Denken und Selbstmodell

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| J01 | C08,F04 | 5–15 | E/S | Read-only isolierter neuraler Internet-/Sensoradapter, eindeutiger Datenkanal und Einheiten, kein Netzschreibrecht, Safety-Gate geprüft. |
| J02 | C06,G06 | 7–20 | E/S | Efference/Prediction/ObservedEffect getrennte Records; Self/External/Mixed/Uncertain/NoEffect Fixtures und Observer-Off Parität. |
| J03 | J02,D06 | 8–25 | S/E | Je Memory/World/Self/Counterfactual/Confidence/Reflection explizites Task- und matched Ablationsergebnis; LLM-off Kontrolle. |
| J04 | F04,J01 | 6–20 | E/S | Körper-/Sensor-/Aktor-Kontrakt, simulierte Umgebungsbelege und klare Safety/Privacy-Boundary; keine reale unkontrollierte Aktuation. |
| J05 | J02,J03,I03 | 10–30 | S/T | T1–T6 einzeln operationalisiert, vorab Falsifikation, matched nichtrekursiver Control, Holdout/Generalisierung; kein automatischer Bewusstseinsclaim. |
| J06 | J01–J05,G05 | 10–30 | S/E/H | Lange Lauf- und verteilte Systemtests mit eindeutiger Identitäts-/Memory-Provenienz; Ressourcenpräflight und Safety, vorab Stopp. |

### P2 K – Wissenschaftliches Gesamtwerk und Veröffentlichung

| ID | Abhängigkeiten | PT | Rolle | Abnahme / messbares Ergebnis |
|---|---|---:|---|---|
| K01 | A02,I06 | 10–30 | S/T | Alle vorhandenen Stränge in modularem Buchinventar zugeordnet; sprachliche Revision, Querverweise und vollständige Lesepfade; generierte Prüfung grün. |
| K02 | K01,I07 | 5–15 | S/E | Abbildungen aus tatsächlichen Daten oder eindeutig konzeptuell, alle RQ/Claims/Quellen/Run-IDs verknüpft; keine verlorenen Abschnitte. |
| K03 | I03,H04 | 5–15 | S/T | Recherchestrategie, Suchdatum/Ein-/Ausschluss, DOI, Autor, Edition, überprüfter Umfang; Neuheitsclaim gegen Gegenliteratur prüfen. |
| K04 | A06,I07 | 3–10 | T/S | Korrekte Research-Profile/ORCID/Software- und Dataset-DOIs, tatsächliche Links/Metadaten, keine namensgleiche falsche Zuordnung; Freigabe vor Veröffentlichung. |
| K05 | A06,H08,I08 | 5–15 | E/S/T/X | Clean/Repro-Demo dokumentiert, unabhängiger Install/Run möglich; Kontaktentwürfe mit geprüftem Adressat, nur nach Freigabe. |
| K06 | K02,K03,I07 | 3–9 | S/T | Jan-6/13/20/26 Checkpoints, nur bei fachlich neuem überprüften Resultat go; Deadline/Einreichungsbedingungen separat verifizieren. |
| K07 | K01–K06 | 6–20 | T/S/X | Modulare Monographie plus fokussierte Papers mit geprüften Claims und Ergebnisgrenzen; externe Freigabe/Submission, keine behauptete Peer-Review. |

## Aufwand und gestaffelte Releasegrenzen

Summierte Brutto-Schätzung der 79 Positionen: **352–1025 Personentage**. Enthält Überschneidungen und mögliche wiederverwendbare Vorarbeiten; nicht mit Kalenderdauer verwechseln. Einzelentwickler plus KI-Unterstützung sind keine parallel arbeitenden Vollzeitteams. Nach dem ersten Integrationszyklus IST-Aufwand und Abhängigkeiten neu quantifizieren.

| Etappe | Planungsfenster (relativ, nicht zugesagt) | Abnahme & Grenze |
|---|---|---|
| Nacht / Woche 1 bis 2 | Stabilisierung P0-A, B-Grundstruktur, C-Vertragsinventar, I03/I04 | Grüne lokale Regression und anschließend echte CI, korrekter Dokumentationsbuild, keine Datenmutation; neuer **Engineering-Kandidat**, keine Lern- oder CUDA-Behauptung. |
| Woche 3–6 | C01–C04 und B-Integrationen, E01, H01/H02-Adapter | C03 exakt (oder explizit blockiert), echte native UI/Config/Trace, Brian2-Referenz, Freigabe nur tatsächlicher Fähigkeiten. |
| Woche 7–12 | C05–C08, E02–E07, D01/D03 | Versionsgebundener Lern- und Checkpointvertrag, funktionaler XOR-Nachweis oder ehrlich negativer DATA; keine positive Release-Zusage aufgrund Zeitschätzung. |
| Woche 13–20 | D02/D04–D07, F/G, H03–H08 und I-Experimente | Matched Benchmarks, skalierungsfähige native Laufzeit, sechs-armige Ablation und echte Ressourcenmessung. Freigabe eines **wissenschaftlich ausgewiesenen Kandidaten** nur mit Claims/EVID-Grenzen. |
| Woche 21+ | restliche Architektur-/Simulator-Funktionen, RQ, J und K | Unabhängige Replikation soweit erhältlich, vollständiges Buch/Artikel/Demos, separate Publikationsentscheidung. Unvollständige Bereiche in Roadmap ausweisen. |

**Release B0**: stabiler Engineering-Build, kein wissenschaftlicher "Durchbruch". **B1**: reale Gate-/Sequenz-/Cluster-Parität mit Bedienintegration und reproduzierbarem Minimalmodell. **B2**: kontrollierter Lernnachweis, Benchmarks und Ablation. **B3**: externe Replikationspakete/Gesamtwerk, öffentlich nur nach Autor-Freigabe. Releaseversionen werden nicht ohne tatsächlichen Gate-Stand festgelegt.

Jede Woche Status je ID: open/in progress/blocked/engineering verified/DATA reviewed/EVID accepted/abandoned with reason. Abbruch bei Blocker statt künstlich positiver Darstellung. Keine 36 P0-Positionen parallel auf Kosten realer Ergebnisse.

## Abnahmejournal – Stand 01.01.2027, 22:30 MEZ

| ID | Status | Nachweis / verbleibende Grenze |
|---|---|---|
| A01 | Lokal teilweise abgenommen | Vier Regressionen behoben. Kandidat `46099c04`: 2882 bestanden, 75 übersprungen, 0 fehlgeschlagen (297,84 s). Vollständiger Lauf für `76fec100` läuft; kein neuer CI-Beleg. |
| A02 | Abnahme für diesen Quellenstand | Edition 1.8: 23 verifizierte Referenzen, 21 reproduzierbar generierte Ausgaben, write/check bestanden; eingefrorene Editionen nicht verändert. |
| A03 | Abnahme für geprüften Stand | Strict Governance Audit bestanden; 3730 historische Archivdateien nicht zu DATA/EVID hochgestuft. |
| A04–A06 | Offen | Neuester Kandidat noch ohne komplette CI-/Release-Matrix, kein Release oder Merge in Main. |
| B03 | Teilimplementierung verifiziert | CPU-Referenz und physisch geprüfte 14-/110-Gate-Beispiele im Konfigurator; reale native Runtime-Verknüpfung bleibt offen. |
| B08/H06 | Teilimplementierung verifiziert | Read-only Benchmark-Katalog live auf Vorschau 52445. Brian2 2.10.1: Export von 15000 gepaarten Trace-Zeilen und 787 geordneten Spike-Ereignissen, alle Werte gegen Rohmessung geprüft; weitere Adapter explizit geplant. Research `da5f58d2`. |
| C03 | Numerische Abnahme für aktuelle/neue Fixtures erreicht; ursprüngliche Spezifikation offen | RTX 3060: G_ADD 1000/1000 bit-exakt; aktive N2-14-Gate-Sequenz 100/100, neuer fokussierter 110-Gate-Cluster (5 Neuronen, 9 Synapsen) 100/100, jeweils null Abweichungen. Die historische Originalschaltung ist noch nicht identifiziert und nicht als reproduziert ausgewiesen. Zusätzlich 44-/149-/181-Gate-Graphen je 100/100 bit-exakt. 500 Graphläufe mit 6000 Ticks und 597600 Signalwerten samt Typtags; zusätzlich 1000 skalare G_ADD-Läufe. Vorherige Fehlläufe bleiben erhalten. Research `deb71fce`, `3271a097`, `795ed810`. Ausschließlich Engineering Verification; keine allgemeine CUDA-Lernparität, kein DATA/EVID. |
| C01/C02/C04/C05 | Teilfortschritt / offen | Physische typisierte CUDA-Skalargraph-Referenz ist implementiert; vollständiger Gate-Katalog, nativer Lernruntime-Vertrag, allgemeine Backend-Parität und frei konfigurierbare Ausführung noch nicht abgenommen. |
| D01/D03/I03 | Offen | Kein autonom gelerntes XOR >90% nachgewiesen; keine nachträgliche Lockerung der Learning-Off-Schwelle. Prospektiv eingefrorene Protokolle und alle Kontrollen erforderlich. GEN001-V2 negativer Befund bleibt unverändert. |

Alle anderen Positionen bleiben gemäß Plan offen, sofern kein positionsspezifischer Abnahmebeleg vorliegt. Technische Verifikation und wissenschaftliche Evidenz bleiben getrennt. Artefaktverzeichnisse: `research/reports/c03-scalar-gate-20270101`, `research/reports/c03-scalar-graphs-20270101`, `research/reports/c03-n2-and-focused-cluster-20270101`, `research/reports/benchmark-exchange-brian2-20270101`.
## Abnahmejournal – Stand 01.01.2027, 22:55 MEZ

- **A01/A04**: `76fec100` 2888 Tests bestanden, `4ff27c76` 2902 bestanden, jeweils 75 dokumentierte Skips und null Fehler. Vollregression für den neuesten Kandidaten `17f9444f` läuft. Fixierte Black-/Ruff-Prüfungen (969 Python-Dateien), Mypy (384 Quelldateien), Pyright-Projektumfang (238 Dateien) und zusätzlicher CI-Integrationsumfang (13 Dateien) für `17f9444f` lokal grün. Unveränderte ursprüngliche Fehlprotokolle archiviert. GitHub CI/Release nicht als grün behauptet.
- **C03/C08**: Erneut physisch auf der RTX 3060 `e01c1342` nach Format-/Typkorrektur: 1000/1000 skalare G_ADD sowie 500/500 Graphläufe (44/149/181/14/110) mit 597600 exakt gleichen Signalwerten und Typtags. Zusätzlich tatsächliche offizielle Wave-4-D1/D2 (1 Test), Recurrent-/Plasticity (24 Tests), Builder-D3c (3 Tests) und FE3-CPU/CUDA-D3c (3 identische Trajektoriepunkte, FE2 zehn Wiederholungen) an `76fec100` bestanden. Trace- und Input-Hashes exakt; kein Nachweis der gesamten kanonischen Lernsemantik, keine allgemeine PAN-Parität und kein wissenschaftliches DATA/EVID. Originale aller Wiederholungen vollständig durch Hashindex auffindbar, 58 byte-identische Dateien aus früherer Research-Sicherung wiederverwendet (49,46 MB Rohdaten, 26,3 kB neue C03-Dateibytes). Research `a7e8b8e2`, `a0195caf`.
- **B02/B03/C04**: Der zentrale Konfigurator führt eine begrenzte tatsächliche Wave-4-Recurrent-CPU-Probe aus: frei bearbeitbare Neuronen- und Synapsentabellen, Eingangsströme pro Tick, Reward, parametrierte Referenzprofile, identitätsgebundene CSR-Kanten und 64-Bit-IDs als verlustfreie Dezimalstrings, reale Spike-/Zustandsanimation und exportierbare Prüfreceipts. Lokale HTTP-Prüfung mit Hashbindung, aktiver Experiment-Sperre und Negativkontrollen. Edge-Browser-QA: 2 echte Spikes, nach geänderter 3-Zellen-Konfiguration 1 Spike, tatsächlicher Reward 0,5, 390px mobile ohne Überlauf, null JS-Ausnahmen, Graph vergrößerbar. Grenzen: 32 Neuronen, 64 Ticks, 256 Kanten; nur einzelne isolierte Wave-4-CPU-Region (keine volle Core-/Playground-/CUDA-Mischruntime, kein Experimentstart). `17f9444f`, QA im Research `a0195caf`.
- **D01 vorbereitend**: neue generische native 38-Zellen-Koinzidenzarchitektur (16 Sensor-, 16 Koinzidenz-, 6 Ausgabezellen, 224 echte Synapsen), gleiche vier symmetrische Eingangspaarungen für jede zukünftige Aufgabe, keine Zielwerte oder Aufgaben in der Vorwärtsberechnung. Alle Kanten bleiben für die vorhandene native Three-Factor-LearningEngine plastisch. Sieben technische Tests zeigen vier symmetrische Koinzidenzgruppen, Einzelreiz-Negativkontrolle, unveränderte Gewichte vor explizitem Reward, unterschiedliche positive und negative native Gewichtsänderungen, Zero-/Learning-Off-Kontrolle sowie reproduzierbare Episoden-Grenzzustände; **kein Training gegen eine Wahrheitstabelle, kein gelerntes XOR, keine DATA/EVID**. Quellcode `e01c1342`, in `17f9444f` integriert. Kandidat noch separat, nicht Main/Release.

### D01 – prospektiver Protokollentwurf (noch nicht eingefroren / kein Lauf gestartet)

- Hypothese: Ein generischer, nicht auf den Zielwert verdrahteter nativer Zwischenlayer mit tatsächlichen Koinzidenzspikes und kausalem skalarem Reward ermöglicht das Lernen von AND, OR und XOR. Die Koinzidenz-Basis ist vorstrukturiert, kein Nachweis selbst erlernter Merkmalsbildung; die Ausgangsgewichte und alle weiteren Kanten sind adaptiv. Vergleiche mit rein additivem Altansatz und später dynamisch entstehender Struktur getrennt. Nur CPU zuerst; GPU-Parität als eigener Vergleich.
- Primäre statistische Einheit ist Seed, nicht abhängiger Einzeltrial. Vorgeschlagene 12 vorab fixierte Seeds 41001–41012 (≥3 gefordert), 80 Epochen mit je vier gleich häufigen Wahrheitstabellen-Zeilen, Reihenfolge pro Seed/Epoche fest determiniert. Alle AND/OR/XOR-Aufgaben verwenden dieselbe Architektur und Initialisierungsverteilung, ohne Label in der Vorwärtsfunktion. Output zählt tatsächliche native Spikes; bei Gleichstand oder Stille Abstention, primär als falsch gewertet; Coverage separat. Holdout pro Seed 48 explizit getrennte, reproduzierbar jitter-/dropout-variierte Reizmuster (12 je Kombination, Seed +100000), ohne Exploration/Lernupdate. Dies misst Transfer auf veränderte Reizmuster, nicht unbekannte Wahrheitstabellen-Zeilen.
- Pro Aufgabe und Seed: skalare Lerngruppe, Learning-Off, Zero-Reward, zufällig entkoppelter (yoked) Reward, Random-Labels. Für Random-Labels je logischer Zeile unabhängig vorab 40 Null-/40 Eins-Ziele über 80 Epochen permutieren; keine feste einzelne Vier-Zeilen-Permutation, die versehentlich das echte XOR reproduzieren könnte. Yoked bewahrt die Häufigkeit tatsächlicher Skalare, permutiert sie Seed-weise unabhängig von Aktion/Reiz. Identische Testsplits und Publikation aller Seeds/Arme.
- Unveränderte Nutzergrenzen für jede relevante Seed-Gruppe: XOR >90%, AND/OR >90%, Learning-Off <50%, Random-Labels <60%. Bei 48 Trials entspricht das mindestens 44 richtigen, höchstens 23 bzw. 28 richtigen. Strikt <50% kann einen konstanten Prädiktor mit genau 50% auf balanciertem XOR verwerfen und kann auch einen Antiprädiktor passieren lassen; kein stilles Aufweichen, zusätzlich Coverage und gepaarte Überlegenheit gegen Off/Zero/Yoked/Random-Labels berichten. Prospektiv gepaarte exakte Sign-Flip-Prüfung auf Seed-Differenzen, Holm über vier primäre XOR-Vergleiche, alpha 0,05, Effekt und Unsicherheit. Ergebnisse, die nur einen Teil erfüllen, klar als begrenzt/negativ ausweisen.
- Gesamtbudget Entwurf: 3 Aufgaben × 12 Seeds × 5 Arme × 320 Trainingsepisoden = 57.600 Episoden (691.200 Ticks) plus 8.640 Holdout-Episoden. Protokoll, Datenaufteilung, Kontrollströme, Native-Gate-Konfiguration, Quell-Commit und Hash vor dem Lauf einfrieren. Episodenprotokoll mit tatsächlichen Spikes, Input/Reward, Aktion/Abstention, Delta-Updates und vollständiger rekonstruierbarer Gewichtshistorie; komprimierte append-only Daten statt redundanter Gewichtsvektoren, Ressourcenmessung und vollständige Fehlermeldungen. Stop bei ungültigem Lauf, fehlerhafter Messkette, Ressourcenlimit (unter 2 GiB freiem RAM anhaltend / <5 GiB freiem Speicher), Verlust der Quellidentität oder Testfehler; keine Schwellenänderung, kein stilles Ersetzen eines fehlgeschlagenen Laufs. Noch offen: native Core-Schicht in der zentralen Konfigurationsoberfläche ausführbar integrieren, präregistrierte Auswertung/Artefakte technisch prüfen, den finalen Quellstand einfrieren und erst dann gemäß Reihenfolge starten.
**Nachtrag 22:59 MEZ:** Der exakte Kandidat `17f9444f3621ce15c6a3850573da7388d22d829a` ist jetzt auch in der vollständigen lokalen Regression grün: 2909 bestanden, 75 dokumentierte Skips, 0 Fehler, 275,88 s. Vier kanonische CUDA-Vertragsprüfungen (Importgrenze, unveränderte Kernel-Hashes, draft-semantische Grenze, Paritätsvertrag), Dokumentationskonsistenz, Scientific Maturity/Integrity, Connectome-Integrität, Strict Governance und reproduzierbare Publikationsgenerierung (21 Dateien, 411 Publikationsdateien unverändert) bestanden. Vollständiges lokales Engineering-Receipt `research/reports/engineering-reverification-e01c1342-20270101/FINAL-17f9444f-RECEIPT.json`, Commit `2859d238`. Remote CI, Linux/Pillow-Attestation und Release-Freigabe bleiben getrennt offen; die vollständige native CUDA-Lernsemantik wird weiterhin als `NON_CANONICAL_DRAFT` / `ALIGNMENT_PENDING` ausgewiesen. Nächster Schritt: tatsächliche Core-Ausführung der neuen Koinzidenzarchitektur zentral integrieren und D01 vorregistrieren, bevor ein formaler Lernlauf gestartet wird.

### Nachtrag: Planstruktur maschinell verifiziert (01.01.2027, 23:24 MEZ)

Alle 79 eindeutigen Positionen mit individuellen Abnahmebedingungen, Rollen und Aufwand sind vorhanden. Die 164 aufgelösten Abhängigkeiten enthalten keine fehlenden IDs und keinen Zyklus; Summenspanne 352–1025 Personentage. Der maschinenlesbare Begleiter `MHRN-UMSETZUNGSPLAN-2027-01-01.json` enthält die Planungsdaten ohne automatisch gesetzten Erledigungsstatus. Die vollständige lokale Testserie für den neuesten Codekandidaten läuft; D01 bleibt bis zur erfolgreichen exakten Quellenprüfung und zum Freeze ein Vorschlag. C03-Ergebnisse bleiben technische Verifikation, GEN001-V2 bleibt der separat dokumentierte negative Messbefund, EVID17 bleibt retired.


### Abnahmejournal – Stand 01.01.2027, 23:27 MEZ

- **A01/I03 (lokaler Scope):** `f13d34a7` 2.924 bestandene Tests, 75 dokumentierte Skips, null Fehler, neun kanonische Vertragsprüfungen erfolgreich; D01-Protokoll vor tatsächlichem Lauf quellen- und hashgebunden eingefroren. Keine neue Remote-CI- oder Release-Freigabe.
- **D01 (Messung abgeschlossen, Funktionsabnahme nicht erfüllt):** 180/180 vollständig, 36/36 Lerner-Seeds 24/48 = 50 %, 50 % echte Ausgabegleichstände, keine falschen eindeutigen Antworten. XOR-Vergleiche Holm-p 0,0009765625, absolute Schwelle >90 % nicht erfüllt. Rohdaten vollständig erneut ausgezählt, 720 Same-Engine-Replayzeugen, Research `6d4e3e99`. [Abschlussbericht](../../research/reports/d01-native-local-20270101/TECHNICAL-SCIENTIFIC-REVIEW.md). DATA-Kandidat, menschliche Review ausstehend; D01 bleibt funktional offen.
- **D03:** Separate Gain-Diagnose auf neuen Kalibrierseeds (95201–95212), feste primäre Gain-Stufe 256, unabhängige bekannte und neutrale Messkettenkontrollen; bisher nur Entwicklungs- und Protokollvorbereitung, keine Messung. Alte GEN001-V2-Negativdaten und EVID17-retired unverändert.


### Abnahmejournal – Stand 02.01.2027, 00:01 MEZ

- **A01/I03 (D03 lokaler Scope):** Quelle c29bba92, vollständige Regression 2.929 bestanden, 75 dokumentierte Skips, null Fehler. Lokale Vertragsprüfungen im neuen Freeze bestanden. Der echte Windows-Socketabbruch wurde reproduziert und mit absolut zeitlich/größenmäßig begrenzter Ablehnungsbehandlung korrigiert (keine Freigabe fremder Anfragen).
- **D03 (diagnostische Messabnahme im engen Scope erfüllt):** 12/12 Kalibrierseeds, 2.640/2.640 Episoden, 264 Replayzeugen, Kontrollkette 48/48; Gain 256 96/96 aktiv vs nominell 0/96; p = 0,000244140625. Gain 256 nicht selektiv, alle drei Arme mehrfach. Explorativ Gain 16: 92/96 richtige vs 0/96 beide Kontrollarme. [Originaldaten und Bericht](../../research/reports/d03-gain-diagnostic-fix01-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md), lokal 742cb4b6. Menschliche Review offen, keine neue EVID, kein D01-Erfolgsnachweis.
- **D01 (Folgeentwicklung, nicht abgenommen):** Isolierte native CPU-Lernmaske auf 96 Ausgabekanten bei 128 fixierten Sensorkanten, explizite stabile Kanten-IDs, echte Update-/Restore-Verifikation und zentrale Konfigurationsansicht. [Technische Fixture](../../research/reports/native-plasticity-mask-preflight-20270101/TECHNICAL-NOTE.md); vollständige Regression am neuesten Maskenkandidaten läuft. Kein gelernter XOR und kein allgemeiner CUDA-Support.


### Abnahmejournal – Stand 02.01.2027, 00:32 MEZ

- **A01/I03:** GEN16-Quellstand 505e24c4, vollständige lokale Regression 2.933 bestanden, 75 dokumentierte Skips und vier statische Prüfer erfolgreich; exakter prospektiver Protokollhash und einmaliger Freeze verifiziert. Remote CI und Release nicht abgenommen.
- **D03/D06 (begrenzte konfirmatorische Messabnahme):** 562/576 (97,57 %) richtig, alle vorab festgelegten Schwellen und vier Kontrollen bestanden, 24 neue Seeds, 5.280 Episoden, 1.008 Replays. [GEN16-Originaldaten/Review](../../research/reports/gen16-confirmation-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md); vorläufige Antwort RQ-GEN-001, kein autonomes XOR, keine neue EVID, menschliche Review offen. D06 als Gesamtposition weiterhin offen; D01-V2 prospektiv getrennt.


### Abnahmejournal – Stand 02.01.2027, 00:58 MEZ

- **D01 (vorab definierte absolute DATA-Funktionskriterien erreicht):** D01-V2 exakt 720/720 Arme, 36/36 Lerner-Seed-Arme 48/48 für AND, OR, XOR; alle ursprünglichen Kontrollschwellen und vier Holm-Vergleiche erfüllt. Masken-Effekt positiv; negative Tie-Penalty nicht separat bestätigt. [Originaldaten und wissenschaftliche Grenze](../../research/reports/d01v2-factorial-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md). Lokaler DATA-Kandidat, menschliche Review und EVID offen, vorstrukturierte Featurebasis, kein autonomes Denken. RQ-LOGIC-001/002 nachträglich zu vorher eingefrorenem D01-V2 zugeordnet. Vollständige lokale Regression 2.942 bestanden, 75 Skips; keine Remote-CI oder Release-Freigabe.
