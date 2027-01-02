# D01-V2 – nativer Boolescher Lernnachweis im fixierten CPU-SNN

**EXP-LOCAL-D01V2-FACTORIAL-20270102**, Thomas-PC, 02.01.2027, 00:45–00:58 MEZ, 824,997 s. Vollständig 720/720 Arme, 230.400 Trainings- und 34.560 Holdout-Episoden, 264.960 gesamt, 3.179.520 native Ticks. 12 neue Seeds 41101–41112 pro Aufgabe, drei Aufgaben, vier feste Varianten und fünf gematchte Bedingungen; vier vorab festgelegte Kontrollen. Quelle `4b4c01926edfc762da01508dc5418fdb3e36d36e`; exakter Freeze `18d3f785e3d7a2c9dbca92f02b2c3566c9b682287f043c87adf4551357fb51cb`; unveränderter [prospektiver Plan](../d01-v2-factorial-proposal-20270102/PLAN.md) SHA `a4b52fdbf34b516fd6493738d31b68c512d3c2449ec3d8c488bfe1bb2fc700b6`. 2.942 Tests bestanden, 75 dokumentierte Skips, null Fehler, Black/Ruff/mypy/Pyright exit 0. Kein neuer Remote-CI- oder Release-Nachweis.

## Primär – vorab fixierte Variante nur Ausgabekanten plastisch, negativer Gleichstands-Reward

| Aufgabe | Lernen | Learning-off | Zero-Reward | Yoked | Random-Labels |
|---|---:|---:|---:|---:|---:|
| AND | 576/576 | 0/576 | 0/576 | 72/576 | 0/576 |
| OR | 576/576 | 0/576 | 0/576 | 96/576 | 0/576 |
| XOR | 576/576 | 0/576 | 0/576 | 96/576 | 0/576 |

Alle 36 Lerner-Seed-Arme 48/48 korrekt und 48/48 eindeutig abgedeckt. Unveränderte D01-Schwelle ≥44/48 pro Seed, Off ≤23/48, Random-Labels ≤28/48 in allen jeweiligen Armen. Vier vorab festgelegte gepaarte XOR-Tests jeweils Holm-p 0,0009765625. **Alle gemeinsam geforderten primären Anforderungen erfüllt.** Native Ausgabespikes, nicht ein symbolischer Wahrheitswertdecoder. Kein Lerntarget im Vorwärtslauf; skalarer Reward erst nach nativer Aktion.

## Vorab sekundäre Faktorvergleiche und deskriptive Varianten

| Variante | AND | OR | XOR |
|---|---:|---:|---:|
| alle Kanten plastisch / Tie-Penalty | 216/576 | 276/576 | 0/576 |
| alle Kanten plastisch / Tie-Zero | 288/576 | 288/576 | 264/576 |
| nur Ausgabekanten / Tie-Zero | 576/576 | 576/576 | 576/576 |
| nur Ausgabekanten / Tie-Penalty (primär) | 576/576 | 576/576 | 576/576 |

Der vorher festgelegte Masken-Haupteffekt auf XOR ist positiv (Holm-p 0,00048828125). Die separate einseitige Hypothese, dass negative Gleichstands-Rückmeldung verbessert, ist nicht gestützt (Holm-p 1,0); deskriptiv verschlechterte sie die all-plastic Variante. Die nichtprimäre output-only/tie-zero Variante ist deskriptiv ebenfalls perfekt, nicht nachträglich als eigener bestätigender Gewinner. Interaktion rein deskriptiv. **Die stabile vorstrukturierte Merkmalschicht und selektive Ausgabep­lastizität sind der entscheidende beobachtete Kandidat; kein Nachweis selbst gelernter Merkmale oder Topologie.**

## Integrität und Aussagegrenzen

Unabhängige vollständige technische Neuauszählung aus Rohspike-IDs, Episodenordnung, Gewichtsänderungen, Reward-/Yoke-/Label-Aufzeichnungen und direkter Seed-Level-Statistikkonvolution: 720 Arme, 264.960 Episoden, SHA `7ff93c0a21bed960be799b69cff340aa1898ce635182e6a152c4a230133b5d47`. Der native Runner verifizierte zusätzlich erste/letzte Trainings- und Holdout-Episoden per Same-Engine-Replay pro Arm (2.880 Witnesses). Originalanalyse SHA `ae39350d5901e55ab9212d0ad0068e03b04dc515dc80b39fb7415a6b2f14d095`. 7202 gepackte Originaldateien (720 Roharme + unveränderliche Fortschrittsmarker), 27 direkt gespeicherte Originale; alle ZIP-Mitglieder einzeln rückgelesen und hashverifiziert.

Die vier Wahrheitstabellen-Zeilen waren in der Trainingsmenge vorhanden. Holdout variiert Jitter und Dropout bekannter Zeilen, nicht unbekannte logische Aufgaben. Die symmetrische 38-Neuronen-/224-Synapsen-Koinzidenzarchitektur bildet die Eingangsmerkmale vorab ab; 128 Sensorkanten bleiben fixiert, 96 Ausgabekanten werden nativ trainiert. Keine Aussage über autonome Merkmals-/Strukturbildung, autonome Zielentstehung, Denken, größere Skalierung, allgemeine Lernfähigkeit, CUDA-Lernparität oder unabhängige externe Replikation. D01-V1 (50 %/Gleichstände) und GEN001-V2 (0/480) bleiben unverändert.

Der D01-V2-Protokoll-Freeze lag vor Datenerhebung vor; neue formale Fragen RQ-LOGIC-001/002 werden erst jetzt als nachvollziehbare **Nachtragszuordnung** angelegt, nicht rückdatierte Preregistrierungen. DATA-Kandidat zur tatsächlichen menschlichen Review; keine neue EVID-Promotion oder externe Peer-Review.

Quellen: [Originalanalyse](original-run/analysis.json), [Freeze](original-run/frozen.json), [unabhängiger Recount](D01V2-RECOUNT-20270102.json), [verlustfreier Archivindex](archive-index.json), [EVID-Review-Kandidat](EVIDENCE-REVIEW-CANDIDATE.json).
