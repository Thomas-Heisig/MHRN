# Befunde – was tatsächlich untersucht wurde und was daraus folgt

[Leseführung](README.md) · [Manuskript Teil IV](MANUSCRIPT.md#iv-empirische-untersuchungen-und-befunde) · [Teil X: Diskussion](MANUSCRIPT.md#x-synthese-und-kritische-diskussion) · [Themenregister](THEMENREGISTER.md)

Diese Darstellung trennt die registrierten Evidenzentscheidungen von DATA, technischen Demonstrationen und zukünftigen Untersuchungen. Sie ersetzt nicht die [kanonische wissenschaftliche Bilanz](../../CURRENT_SCIENTIFIC_STATE.md) oder den [Original-Claim-Ledger](../2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md). Redaktionsquellenstand: `a72c38c984a7e1309599dddaa81b0df82d048b3b`, 30. Dezember 2026. Keine neuen Experimente oder Reviews durchgeführt und keine neuen EVID erzeugt.

## Registrierte und historisch dokumentierte Evidenz

| Untersuchungsgebiet | Tatsächlicher Befund | Reichweite und offene Prüfung |
| --- | --- | --- |
| Persistenz und Zustand (`EXP-DET-0001`, `EXP-STOR-0001`) | Die 16 älteren, wiederholten EVID-Identifikatoren dokumentieren Restart/Restore und B5D-Roundtrip, zwei zugrunde liegende Versuchslinien. | Nicht 16 unabhängige Studien; technische, eng begrenzte Zustandsprüfung. |
| Einzelneuronen – [EVID-2026-18](../../registry/evidence/EVID-2026-18.json) | Interne Promotionsreplikation mit externem Brian2-Referenzmodell, scoped Izhikevich/LIF-Verträgen und frischen Seeds 22001–22003. | Lokal definierte Übergangs-/Reset-/Refraktärbedingungen; historisch negative freie Trajektorien bleiben erhalten. Keine direkte Biologie-/allgemeine numerische Äquivalenzbehauptung. |
| Topologie und Dynamik – [EVID-2026-19](../../registry/evidence/EVID-2026-19.json) | Sechs Bedingungen, 64 Neuronen, 246 Kanten, Gewicht 55, 128 Ticks, 20 frische gepaarte Seeds 6301–6320. | Bounded Ausbreitungs-/Latenzbefund; Nullkontraste und Aktivierungssättigung. Kein genereller Vorteil der 5D-Adressierung, kein Lernen, kein Skalierungsbeweis. |
| Zeitordnungsfunktion – [EVID-2026-20](../../registry/evidence/EVID-2026-20.json) | Sechs Neuronen, vier Synapsen, zwei Eingangskanäle, azyklisch, 20 frische gepaarte Seeds / 120 Läufe. Median der Forward/Reverse-Klassifikation 1,0 intakt gegenüber 0,0 bei zerstörter Kanalidentität. | Eingefrorener Decoder, separates Simultan-Task-Adequacy, Sättigung und kleine Architektur. Kein automatischer Funktionserwerb, keine neuronale Langzeitgedächtnis- oder allgemeine Schlussfolgerungsleistung. |

[Alle vorhandenen EVID-Originalakten](../../registry/evidence/): 19 erhaltene Dateien, wobei EVID-2026-17 ausdrücklich retired ist. Nummern bleiben unverändert und werden nicht wiederverwendet. Die Befunde sind interne, sachlich begrenzte Evidenz; externe, autorenunabhängige Replikation wird ausdrücklich eingeladen. Eine Wiederholung erhöht nur die Evidenz für den tatsächlich eingehaltenen Vertrag.

## DATA, Grenzen und nützliche Gegenbefunde

| Untersuchung | Was erhalten und sichtbar bleibt | Was noch offen ist |
| --- | --- | --- |
| Stage 1 – spezifische 5D-Geometrie und Effizienz | Frühere 5D-Prüfung ungeeignet für den stärkeren Claim; die Effizienz-Präregistrierung scheiterte am Recruitment-Matching-Kalibrierungsgate. | Stärkere Hypothese nicht geeignet getestet. Weder generelle Überlegenheit noch generelle Widerlegung ableitbar. |
| Stage 4 – MSBA (modalitätsspezifische synaptische Bahnarchitektur) | Historische E01–E05 DATA-only zu synthetischen Modellen, Ressourcen-/Payloadvergleichen. | Zusätzliche kausale Funktionskontrolle, Transfer und unabhängige Replikation. |
| Stage 5 – synthetisches Embodiment | Historische 360 Läufe unter dem eng bezeichneten H-EMB-001-A-Regime. | Kein Nachweis realweltlicher Übertragung, allgemeiner Agentenkompetenz oder autonomen Funktionserwerbs. |
| Stage 6 – semantische Verdichtung und Replay | CL-001 begrenzter Mechanismusbefund gegen naive Basis; CL-002 und CL-003 bestätigen keinen Zusatznutzen semantischer gegenüber matched raw replay. CL-003: 84 Läufe aus 12 × 7 Einheiten; C3 positiver Kontrast gegenüber zerstörter Zufallsstruktur, C1, C2 und C4 nicht erfüllt. | [Human Review](../../experiments/EXP-S6-SEM-CL-003/results/results.json.review.json) dokumentiert `accepted_as_interpretation`, nicht EVID. Kein Beweis allgemeiner Untauglichkeit von Kompression. [Historisches Stage-6-Ledger](../2026-09-15_recursive-epistemics_v1.7/STAGE6_CL001_CL003_BALANCE.md). |

Weitere historische Arbeitsstände sind im [vollständigen Originalmanuskript](../2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md) und den erhaltenen [Originalfragen, Hypothesen und Claims](THEMENREGISTER.md) dokumentiert. Die internen Reifegrade Stage 0 (92,5 %) und Stage 1 (85 %) erfassen konkrete Projektverträge und keine unabhängige Quantifizierung geistiger Fähigkeiten.

## Technische Demonstrationen und Softwareprüfung

| Technisches Artefakt | Tatsächlicher Umfang | Was damit nicht gezeigt wurde |
| --- | --- | --- |
| [CPU-Logikdemonstrator](../../../scripts/examples/native_logic/README.md) | 22 LIF, 48 Synapsen, kontrollierte Verdrahtung sowie überwachtes Teacher-Pairing; AND und OR je 144 Muster korrekt. Disconnected, learning-off und sham-eligibility je 144 Enthaltungen; swapped je 144 falsche Ergebnisse. Gemischte Störung: 99 korrekt/45 Enthaltungen bzw. 105/39. | Musterwiederholungen sind keine 144 unabhängigen Initialisierungen. Externer Lehrer während Training, im Test getrennt; alle vier Kombinationen trainiert. Keine unüberwachte/autonome Funktion, kein XOR-Nachweis, keine DATA-/EVID-Promotion. |
| [Physische Hardware-Akzeptanz vom 29.12.](../../../docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json) | RTX 3060, Wave-4 D1/D2, Builder D3c und FE-3 eingefrorener Umgebungsausschnitt; D2 vertragliche Toleranz 10⁻⁴. | Kein vollständiger GPU-Rekurrenz-/Lernmatrixnachweis, kein CPU/CUDA-Speedup, keine vollständige PAN-Hyperstate-Parität. CUDA-Lernen bleibt Entwurf mit `ALIGNMENT_PENDING`. |
| [Software-Release Alpha.9](../../../releases/v0.6.0-alpha.9.json) | Source-freeze `cfa75d5150309a6ddc82463ab3d9275d1241f11e`, gebundene technische Baseline 2459 passed/69 skipped/0 failed; Gate A22/B24/C17. Kontrollierter CPython-3.13-Nativinstaller für definierte Platformen. | Getrennt von wissenschaftlichen Versuchsergebnissen. Globaler gewöhnlicher Paketvertrieb `not_ready`; keine ungebundene Release-, Installations- oder Ausführungsfreigabe. |
| Integrationsquellenstand 30.12. | Develop `a72c38c984a7e1309599dddaa81b0df82d048b3b`, vor Autorenrevision geprüfte CI 14/14 erforderliche technische Jobs erfolgreich. | Kein Rückschluss auf später geänderten Source-Hash, keine nachträgliche Übertragung auf die Manuskript-/Experimentdaten. |

## Datierte aktuelle technische Wiederholung (nichtkanonisch)

[Zwischenvermerk 30.12.2026, 15:06 CET](KAMPAGNENNOTIZ_2026-12-30.md), tatsächliche zu diesem Zeitpunkt berichtete 14 Serien/497 technische Rohbeobachtungen auf veröffentlichtem Alpha.9-Stand. Enthält begrenzte Lernkontrollen, Nullaktivität, fehlende Zeitordnungsdiskrimination, divergierende historische Zustands-/Sequenzhashes und gemessene modellbezogene Vergleiche; keine neue wissenschaftliche DATA/EVID oder unabhängige Reviewentscheidung. Die laufende Kampagnenakte bleibt separat, neue Resultate werden erst bei tatsächlicher Review in einen späteren Manuskriptstand integriert.

## Nächste Fragen (keine neue Versuchsausführung)

1. Vollständige bestehende Baseline-Experimentreihe im festgelegten sauberen Umfeld einschließlich zulässiger Wiederholungs- und Reviewentscheidung abschließen. Ergebnisse, Nullfälle und nicht auswertbare Versuche dokumentieren. Kein Ersatz durch eine neue Demonstration.
2. Erst danach die kleine zusätzliche, überprüfbare CPU-Funktionsstudie planen: Aufgabe, Lernregel, zeitlich und strukturell getrennte Daten, feste Auswertung, vollständige negative Kontrollen, Seeds, Abbruch- und Erfolgskriterien. Nicht aus dem obigen Lehrdemonstrator auf autonomes Lernen schließen.
3. In einem davon separat präregistrierten zukünftigen Protokoll eine definierte Stimulation bzw. die interne Spike-Aktivität untersuchen: kontrolliert stimuliert vs. Sham/ohne Eingabe; gleiche Ausgangszustände und Seeds; Aktivitätsrate, Laufzeit, räumlich-zeitliche Fortsetzung nach Ende des Inputs; getrennt reine Aktivität, organisierte Dynamik und messbare gelernte Funktion. Baseline unverändert archivieren. Die zusätzliche Hypothese unterscheidet individuelle Schwellen, separat begrenztes Zell-/Synapsenwachstum und erst später eingeführte kontrollierte sensorische Kanäle; gleiches Budget, Wachstums-Ablation, zeitgesteuerter Zuwachs und strukturierte/permutierte/Nullinputs bilden eigene Kontrollen. Keine biologische oder subjektive Gleichwertigkeit behaupten.
4. Nach tatsächlicher scoped CPU-Validierung kann mit separatem Vertrag CUDA-Inferenz untersucht werden; Ausrichtung aller Lernregeln und vollständige D1/D2/D3-Matrix bleibt eine weitere Arbeit.

Alle vier Zeilen sind Arbeitsvorschläge bzw. Voraussetzungen, keine neu eingetragenen kanonischen Richtungen oder Ergebnisse. Die bestehende Terminologie/Registry wird vollständig erhalten. [Unabhängige Replikation, Fehlermeldung und externe Reproduktion](../../../INDEPENDENT_REPLICATION.md) ermöglichen eine sachliche Korrektur dieser Bilanz.

Die vollständigen [P0–P4-Entwurfsbedingungen](EXPERIMENT_FIRST_SPIKE_DEVELOPMENT.md) und [gesonderten Funktions-, GPU-, Architektur- und Benchmarkprotokolle](ENTWICKLUNG_UND_VALIDIERUNG.md) machen diese offenen Fragen operational prüfbar, ohne irgendeine bereits bestätigte Eigenschaft zu behaupten.
