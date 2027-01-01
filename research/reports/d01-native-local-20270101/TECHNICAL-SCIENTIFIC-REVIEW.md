# D01 – abgeschlossen, Abnahmekriterien nicht erreicht

**EXP-LOCAL-D01-NATIVE-20270101** – Thomas-PC, CPU – 01.01.2027, 23:24:30–23:27:30 MEZ.

Die prospektive, hashgebundene Planung bleibt unverändert. 180/180 Arme, 12 unabhängige Seeds je Aufgabe, 57.600 Trainings- und 8.640 Holdout-Episoden, 794.880 native Ticks, Laufzeit 180,70 s. Keine ungültigen oder ausgeschlossenen Läufe. Aus den Originalspikes wurden alle 8.640 Holdout-Entscheidungen und Gewichtsänderungen unabhängig von den gespeicherten Scores erneut ausgezählt; 180 Armquittungen, vollständige Rohdatenhashes und 720 Same-Engine-Replayzeugen stimmen. Analyse vollständig aus der Nachrechnung reproduziert. Das ist keine unabhängige zweite Implementierung und kein menschlicher Review.

## Vorab definierte Ergebnisse

| Aufgabe | Learning | Coverage | Learning-off | Zero | Yoked | Random-Labels |
|---|---:|---:|---:|---:|---:|---:|
| AND | 288/576 (50 %) | 50 % | 0/576 | 0/576 | 0/576 | 7/576 |
| OR | 288/576 (50 %) | 50 % | 0/576 | 0/576 | 0/576 | 7/576 |
| XOR | 288/576 (50 %) | 50 % | 0/576 | 0/576 | 0/576 | 7/576 |

Alle 36 Learner-Seed-Ergebnisse exakt 24/48; gefordert mindestens 44/48 (>90 %). XOR-Random-Labels 7/576; XOR vs vier Kontrollen jeweils p-Holm = 0,0009765625, aber **alle numerischen Erfolgskriterien nicht erfüllt**. Nicht als gelerntes XOR/AND/OR oder EVID ausweisen. Die Abdeckung zählt mit: alle gedeckten Learnerfälle waren richtig, aber weitere 50 % blieben Gleichstand. Der Cue-Transfer betrifft neue Reizjitter/Dropout-Varianten bereits bekannter logischer Kombinationen, nicht unbekannte Wahrheitstabellenzeilen. Vorgegebene generische nichtlineare Koinzidenzstruktur, kein Beleg selbstorganisierter Merkmalsbildung.

## Post-hoc-Diagnose – nicht präregistrierter Effekt

Bei allen drei Aufgaben waren jeweils 288 nicht gedeckte Holdoutfälle **nicht stumm**, sondern Gleichstände beider gleichzeitig feuernder Ausgaberails. XOR: 00/11 je 24/144 korrekt, 01/10 je 120/144 korrekt. Kein falscher eindeutiger Fall. Nach Lernen traten auch in nicht erwarteten Koinzidenzgruppen Spikes auf; z.B. XOR 00/11 je 960 zusätzliche Spikes, 01/10 je 192. Das ist eine konkret beobachtete Selektivitäts-/Konkurrenzgrenze, keine bereits kausal bewiesene Erklärung.

Mögliche separate Folgehypothesen: (a) unselektive Plastizität der vorgeschalteten Koinzidenzgruppen; (b) fehlende outputseitige Konkurrenz/Normalisierung; (c) zu hohe gemeinsame synaptische Dosis bei einzelnen Reizen. Kontrollierte, vorab eingefrorene Faktorvariation auf neuen Seeds erforderlich. Keine Veränderung der Originalschwellen oder des abgeschlossenen Laufs. D03 (GEN001-V2-Diagnose) bleibt eine gesonderte Aufgabe; der alte negative GEN001-Befund bleibt gültig und EVID17 bleibt separat zurückgezogen.

Klassifikation: **lokaler DATA-Kandidat, menschliche Review ausstehend; keine EVID-Promotion**. Der mögliche begrenzte Effekt ist nicht gleichbedeutend mit der vom Nutzer definierten D01-Abnahme. Kein wissenschaftliches Erfolgssignal auslösen.
