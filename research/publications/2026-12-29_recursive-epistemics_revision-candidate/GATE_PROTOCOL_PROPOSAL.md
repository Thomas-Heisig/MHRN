# Ergänzender Protokollvorschlag: neuronale logische Funktion auf CPU, anschließend CUDA

**Status: PROPOSAL_ONLY — kein Freeze, kein registriertes RQ, keine Ausführungsautorisation, keine DATA, keine EVID.** Das Dokument ist ein ergänzender Entwurf zur menschlichen fachlichen Prüfung. Es verändert keine bestehende Forschungsfrage, insbesondere weder `RQ-GW-001` noch H-GW-001-A, die vorhandenen Gateway-Präregistrierungen oder deren Bedingungen. Der bestehende Forschungsfahrplan bleibt vollständig. Ausgangsstand: `f0079d0b3e961418904d574717f4a3dc7b87ebdb`. Vor Ausführung ist ein neuer gültiger Quell-Freeze an den freigegebenen Entwicklungsstand zu binden.

## 1. Forschungsfrage und Ziel

**Vorläufige zusätzliche Frage (noch keine ID):** Kann eine kleine MHRN-Architektur aus zwei kontrollierten neuronalen Eingängen die booleschen Funktionen UND und ODER mit einer ausschließlich internen lernenden Komponente so erwerben, dass die Ausgabe in einem unabhängigen Test tatsächlich aus dem erlernten neuronalen Zustand entsteht?

**Arbeitshypothese:** Die deklarierte MHRN-Lernregel verbessert die vorab festgelegte neuronale Testausgabe gegenüber initial eingefrorenen Gewichten, gematchten zufälligen Änderungen und einer zielzerstörten Lernkontrolle. Der Effekt bleibt auf neuen, ausgewogen zusammengesetzten Eingabezeitfolgen bestehen. Eine fehlende Verbesserung ist möglich und wissenschaftlich zulässig. Keine Neuheitsbehauptung für SNN-Logik: siehe Bohte, La Poutré & Kok (2000), [CWI-Originalbericht](https://ir.cwi.nl/pub/4369) zur bereits untersuchten temporal kodierten XOR-Klassifikation.

## 2. Untersuchungsobjekt und Grenze

Zwei disjunkte Eingangspopulationen repräsentieren $x_1$ und $x_2$. Die jeweilige Bitkodierung wird über einen deterministischen externen Encoder aus genau einem Bit pro Kanal erzeugt. Die Kodierung darf keine Zielfunktion berechnen. Ein kleiner, architektonisch vorab deklarierter MHRN-Graph beinhaltet trainierbare Verbindungen zu zwei disjunkten Ausgangspopulationen `OUT0`, `OUT1`. Die Netzparameter, Determinismusscope, Scheduler, Delays, numerischen Zustandsfelder und konkrete Lernregel müssen vor der konfirmatorischen Erhebung eingefroren werden. Als erste Realisierungsvariante soll der bestehende kanonische CPU-Lernpfad geprüft werden. Keine Ersatzlösung mittels externem MLP, Logik-Lookup, LLM, target_activity im Test oder nachträglich optimiertem symbolischem Decoder.

**Decoder:** Im vorher fixierten Antwortfenster wird ausschließlich die Anzahl der Spikes in OUT0 bzw. OUT1 verglichen. Größerer Count entscheidet. Gleichstand, kein Spike oder Verletzung des vorab bestimmten Gültigkeitsvertrages ergeben `invalid_output` und werden als **falsch** gezählt. Der Decoder ist nicht trainierbar, kennt kein Eingabebit, keine Testzeilenposition und keinen Reward. Vor dem Test ist seine Implementierung samt Hash und Blindness-Contract zu binden. Keine nachträgliche Schwellenwahl.

**Ziel:** Die beiden getrennten Trainermodelle UND bzw. ODER teilen dieselbe deklarierte Basisarchitektur, identische Budgets und Seeds, aber dürfen verschiedene trainierte Parameter besitzen. Die Wahrheitstabelle ist:

| x1 | x2 | UND | ODER | XOR (eigene spätere Untersuchung) |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 |

## 3. Kontrollbedingungen und Blindheit

Die vier neuronalen Bedingungen erhalten bei jedem gepaarten Seed dieselbe Initialisierung, Eingabetypen, Anzahl der Beispiele und vorab bestimmte Ressourcen. Ist eine vorgesehene Kontrolle mit dem konkreten Backend nicht sinnvoll ausführbar oder nicht gematcht, wird der Entwurf vor Freeze revidiert; im konfirmatorischen Lauf wird nichts improvisiert.

| Arm | Bedingung | Vorab festzulegende kausale Abgrenzung |
|---|---|---|
| A | Gelernt, deklarierter kanonischer CPU-Lernpfad | Ziel/Reward ist nur während des Trainings am Lerninterface verfügbar. |
| B | Init-frozen | Identische Ausgangsinitialisierung wie A, keine Lernmutation; dokumentiertes Null-Update. |
| C | Random updates | Nicht zielgerichtete Mutation mit vorab gematchtem Ereignis-/Parameterbudget und denselben Grenzen; kein nachträglicher Abgleich an beobachteten Test-Outcomes. |
| D | Shuffled reward/label | Identische Lernregel, aber vorab zufällig permutierte bzw. paarungszerstörte Zielzuordnung im Training; Labels nur in diesem Kontrollarm verändert. |
| E | Handkodierte boolesche Referenz, ausschließlich Prüforakel | Validiert Eingabe-/Ausgabedefinition und Wahrheitstabelle ohne neuronalen Leistungsclaim; weder Gewichte noch Ausgabe des neuronalen Testpfades werden daraus erzeugt. |

Die Testausführung wird aus einem eingefrorenen Trainingscheckpoint in einer getrennten Ausführungsinstanz gestartet. Lern-, Target- und Reward-Kanäle sind dort deaktiviert bzw. nicht erreichbar. Eine gesonderte Auswertungsfunktion erhält erst nach abgeschlossenem Rohtrace die Testlabels für den Vergleich. Inferenzdatenhash, Decoderhash, Checkpointdigest und Prüfdateien sind gebunden. Der neuronale Ausgabepfad kennt nur Eingänge, zulässigen Zustand und feste Auslese. Testreihenfolge und Testlabels stehen nicht in der Runtime-Konfiguration. Der Test darf keine externen Netzwerke oder Hilfsmodelle aufrufen. Gewichtsdigests vor und nach jedem Testblock belegen eingefrorenen Zustand; geänderte Gewichte bedeuten ungültigen Lauf.

![Kontrollarme, unabhängiger Test und fester Decoder.](figures/08-controls.svg)

## 4. Prospektiver Entwicklungs- und Konfirmationsplan

### P0 — Engineering ohne wissenschaftliche Aussage

Festlegen eines dokumentierten kleinen Netzes (Vorschlag: höchstens 64 Neuronen/512 Kanten), eines benannten aktuellen CPU-Modell-/Lernvertrages, der Gewicht-/Delay- und Zeitfenstersemantik. Ein reines Probe-Setup darf zur Prüfung von I/O, Lookupsperre, Decoder, Checkpoint, Ressourcengrenzen und Kontrollarmen dienen. Verwende ausschließlich getrennte Kalibrationsseeds `97001–97005`, keine späteren Konfirmationsdaten. Die Zielkodierung, Schwellen, Dauer, Lernregel, Topologie, Normalmodus und Belastungsfenster werden nach P0 eingefroren; die hier genannten Vorschläge sind noch nicht als bestehende Implementierung zu verstehen. Wenn die Lernregel nicht über die erforderliche Schnittstelle verfügt, ist zunächst eine konkrete Implementierungsaufgabe mit unit-/integrationstestbarer Semantik erforderlich. Keine scientific data generation im Engineeringpfad.

### P1 — CPU UND/ODER

Vorgeschlagene Konfirmationsseeds `97101–97120` (20 unabhängige gepaarte Seed-Wiederholungen für jede Zielfunktion und jeden der vier neuronalen Arme). Kein Seed-Ersatz nach Betrachtung der Ergebnisse. Vorgeschlagener Mindestplan: je Seed/Funktion/Arm 40 vollständige Trainingsblöcke à vier gleich häufige Kombinationen (160 Versuche) im unabhängig permutierten Trainingsplan. Separater Test mit 100 Versuchen je Eingangskombination (400 Versuche je Seed/Funktion/Arm). Genau dieselben vier Kombinationen müssen enthalten sein; „unbekannte Eingaben“ bedeutet hier **neue Reihenfolgen, Zeitlagen und ggf. Störmuster**, nicht ein fünftes boolesches Eingabepaar. Konkrete zulässige Zeitverschiebungen (z. B. ±1/±2 Ticks) und Störmuster werden nach P0 vor Freeze bindend festgelegt. Die Testdaten dürfen nicht für Parameterwahl, Frühstopp, Decodertraining oder Neuverdrahtung verwendet werden. Reset zwischen Beispielen setzt den vereinbarten dynamischen Zustand zurück, nicht gelernte Gewichte. Training und Test werden separat geloggt. Ein separater Timing-Holdout ohne Reward soll Generalisation unter definierten geänderten zeitlichen Bedingungen messen; sein Generierungsplan wird vor der Ausführung eingefroren.

### P2 — XOR (separate Präregistrierung)

Nur nach fachlicher Review von P1. XOR ist nicht linear separierbar. Der neue Vertrag muss eine passende nichtlineare neuronale Struktur und kausale Ablationen definieren. Er darf nicht mit dem UND/ODER-Testbudget verwoben oder als nachträglicher Erfolgskanal verwendet werden. Kein automatischer P2-Start, falls P1 gelingt oder fehlschlägt.

### P3 — CUDA mit eingefrorenem Lernzustand

Separates technisches Integrationsgate nach CPU-Funktionsnachweis: exakt die für den CPU-Test eingefrorenen Zustände, Gewichte, Eingabeartefakte, Decoder und Zeitschrittsemantik werden in einem nativen CUDA-Backend verwendet. Kein Nachtrainieren, keine Parameterkorrektur, keine CPU-Fallback-Ausführung als GPU-Erfolg. Vorab festgelegte D1 exakte geordnete Ereignis-/Spike-Übereinstimmung und D2 kontinuierliche Zustände innerhalb des deklarierten kompatiblen Vertrages (Wave-4 aktuell $10^{-4}$ nur in seinem Scope), Ausgabe jeder Wahrheitstabellenzeile exakt gleich CPU, vollständige Ergebnisdigests und dokumentierte Geräte-/Treiber-/Backend-Provenienz. Ein Abweichungsfall ist zu lokalisieren, nicht durch nachträgliches Vergrößern der Toleranz zu beseitigen. D3c ist nur dann erforderlich für diesen Funktionsnachweis, wenn die Studie den kausalen Umweltkreislauf tatsächlich nutzt; dann muss genau dieser neue Scope vorab gebunden sein. Keine künstliche Gleichsetzung der backend-spezifischen Fingerprints.

### P4 — CUDA-natives Lernen (separater wissenschaftlicher Versuch)

Erst nach erfolgreicher P3. Der vorhandene GPU-Lernvertrag bleibt `NON_CANONICAL_DRAFT` / `ALIGNMENT_PENDING`, bis die verwendeten konkreten CPU- und GPU-Regeln für benötigte STDP/STP/Eligibility/Reward-Semantik abgeglichen sind. Unit- und Einzelschritt-Tests, Gewichtsänderungen und Schedulersemantik müssen zunächst unter einer gemeinsamen versionierten Spezifikation verglichen werden. Anschließend wieder getrennte, gepaarte vollständige Trainings-/Testkampagnen mit native GPU execution und denselben vorher gebundenen Kontrollen. Gleichwertige Inferenz belegt nicht gleichwertiges Lernen. [Aktueller Vertrag](../../../docs/canonical/CUDA_BACKEND.md), [begrenzte, dokumentierte physische Hardwareabnahme](../../../docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json).

## 5. Vorgeschlagene feste Auswertungsregel für P1

Die unabhängige statistische Einheit ist der gepaarte Seed, nicht ein Spike, Tick oder ein einzelnes Trainingsbeispiel. Die gleichgewichtete Genauigkeit einer Funktion und eines Seeds ist `mean(row_accuracy)` der vier Wahrheitstabellenzeilen. Zusätzlich werden alle Zeilen separat ausgewiesen, einschließlich Fehl-/Abstain-Ausgaben. Ein triviales konstantes Modell kann bei UND/ODER auf einer gleichgewichteten Wahrheitstabelle bis zu 75 % erreichen; daher genügt weder global 75 % noch eine hohe accuracy auf nur einem häufigen Ziel. Trainingserfolg wird nicht als Holdout-Erfolg gezählt.

**Quantitative Kriterien (Vorschlag, vor Freeze zu bestätigen):**

- Primäre Effektgröße pro Seed: `accuracy(A) − max(accuracy(B), accuracy(C), accuracy(D))`; das Maximum pro Seed ist bewusst eine konservative Vergleichsregel, die vorher festgelegt wird.
- Für **beide** Funktionen separat: Median Test-Accuracy Arm A mindestens 0,95; Median jeder der vier Zeilen mindestens 0,90; mindestens 18 von 20 Seeds erreichen in allen vier Zeilen je mindestens 0,85. Dies ist ein Funktionsvertrag, kein allgemeines wissenschaftliches Gesetz.
- Zusätzlich pro Funktion Median-Paarvorteil mindestens 0,10 und gepaartes 95-%-Bootstrap-Intervall über Seed-Differenzen mit Untergrenze >0. Vorgeschlagen: 20.000 deterministisch resampelte Seedpaare, Bootstrap-Seed 97201, einseitiger exakter gepaarter Sign-Test, Holm-Korrektur über die beiden primären Funktionskontraste; korrigiertes p ≤0,05. Report aller Rohwerte und Tie-Behandlung. Kein Nachoptimieren anhand der Ergebnisse.
- Der getrennte Timing-Holdout wird mit denselben Zeilenmetriken ausgewiesen; für die stärkere Robustheitsaussage sollen dieselben Funktionsgrenzen eingehalten werden. Ohne tatsächlichen Timing-Holdout gilt nur der engere Wahrheitstabellenclaim.
- In allen gültigen Testarmen: identischer Eingabevertrag, keine Gewichtsänderung während der Auswertung, keine Ziel-/Reward-Injektion, kein Ressourcenlimit-, Runtime- oder Provenienzfehler. Arm E gibt bei allen vier Zeilen korrekte Referenz aus; ein Fehler in E blockiert die Aussage über alle neuronalen Arme.

Eine korrekt berechnete Wahrheitstabelle ohne Kontrollvorteil ist ein Ausführungserfolg, aber kein kausaler Lernnachweis. Ein sauberer vollständiger und kontrollierter Lauf ohne erreichte Erfolgsschwelle ist ein negativer bzw. nicht unterstützender Befund im festgelegten Regime. Fehlende Seedpaare, invalidity, Leakage, falsch implementierte Kontrolle oder nicht gebundener Source-Freeze machen die betreffende konfirmatorische Aussage **inconclusive/invalid**, nicht negativ. Alle 20 Seeds und alle vier Arme bleiben im Report; keine selektive Ergebnisentfernung.

## 6. DATA und Betriebssicherheit

Pro Seed, Funktion und Arm: Konfiguration, Code- und Datenhash, Ursprung/User-Autorisierung, Graphdigest, vor/nach Checkpoint, Lernereignisse, Updatejournal, Ressourcengrenzen und Abbruchgrund, Rohspike-Ausgaben pro Testbeispiel, unabhängige Testlabels separat gebunden, row-level Auslese, Aggregation sowie genaue Software-/Backend-/Geräteversion. Die kanonische Forschungsgeschichtsschreibung verlangt vollständige Manifest-/Validitäts-/Provenienzfelder nach dem bestehenden [Seed-DATA-Vertrag](../../specifications/SEED_DATA_CONTRACT.md). Vorab definieren: maximale Trainings-/Evaluationsdauer, RSS, Ereignisse je Tick und Speicherbudget. Vorschlag für den kleinen CPU-Lauf: maximal 2 GiB RSS, höchstens 3 CPU-Stunden pro vollständiger Kampagne; P0 muss realistische Budgets bestätigen, bevor sie verbindlich werden. Ein Limit-Verstoß stoppt den Lauf, wird berichtet und nicht durch Training über die Grenze umgangen.

## 7. Entscheidungs- und Freigabecheckliste (alle derzeit offen)

- [ ] Autor prüft den zusätzlichen Forschungszweig, ohne bestehende Ziele oder Protokolle zu ändern.
- [ ] Exakter Source-Stand mit gültigen Git-/CI-/Release-Gates; keine ungeklärte Drift; Ressourcenfreigabe.
- [ ] CPU-Modell, Lernregel, Encoder, fester Decoder und Kontrollarme tatsächlich implementiert und eng getestet; keine Test-Ziel-Einspeisung.
- [ ] Kalibrationsvertrag, exakte Architektur- und Zeitparameter, Seed-/Datensatz- und Holdout-Generierung, Ressourcen- und Auswertungsspezifikation durch Menschen bestätigt.
- [ ] Neue eindeutige RQ-/H-/Claim-/Protocol-IDs beim zuständigen Projektprozess zuweisen, falls autorisiert; kein Alias für alte RQs.
- [ ] Separate Preregistration erstellen, unabhängige Freeze-Datei wirksam binden; einmalige Ausführungsbefugnis ausdrücklich dokumentieren.
- [ ] Versuche erst anschließend ausführen; Ergebnisse samt negativen und ungültigen Fällen archivieren; menschliche Bewertung, gegebenenfalls getrennte EvidenceEngine-Entscheidung.

**Nächster freigabefähiger Arbeitsschritt:** Prüfbarer Engineering-Entwurf der Eingabe, des unabhängigen Auslesewegs und der ausgeschalteten Lern-/Zielkanäle im Test. Keine kanonische Ausführung ohne neue ausdrückliche Autorisierung und gültigen Freeze.
