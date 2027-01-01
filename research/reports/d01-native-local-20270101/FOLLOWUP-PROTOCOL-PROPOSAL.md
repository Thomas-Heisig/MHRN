# D01-V2 – eingrenzbare nächste Ursachenprüfung (Entwurf, kein Freeze)

Ausgangspunkt: D01 [Abschlussbericht](TECHNICAL-SCIENTIFIC-REVIEW.md) und [Rohdatenrecount](D01-RECOUNT-20270101.json). Kein Löschen/Ersetzen oder erneuter Lauf der eingefrorenen D01-Kampagne. Die bisherige absolute Schwelle >90 % bleibt unverändert.

## Neue Hypothesen

H-A: Die Plastizität der 128 Sensorkoinzidenzkanten vermindert die Selektivität dieser vorgegebenen Merkmalsbasis; gezielte Freigabe nur der 96 Ausgabekanten kann die Fehlaktivierung reduzieren. Das ist kein Nachweis selbstorganisierter Merkmalsbildung.

H-B: Belohnung 0 bei Gleichstand lässt eine unproduktive beidseitige Ausgabe bestehen. Ein ausschließlich nach dem tatsächlichen Spike-Commitment angewandter negativer skalarer Reward bei Gleichstand kann Konkurrenzstabilität verändern. Kein Zielsignal darf bei Gleichstand in Vorwärtsdynamik oder Decoder eingehen.

## Vorläufiges faktorielles Design

Neue unabhängige Seeds 41101–41112 (vor Freeze expliziter Kollisionscheck). Zwei Faktorstufen Lernmaske (alle Kanten / nur Ausgabekanten), zwei Faktorstufen Abstentionsfeedback (0 / -1), je AND/OR/XOR, je echte Lerner-, Learning-Off-, Zero-, Yoked- und unabhängig randomisierte Labels-Bedingungen. Identische Eingänge, Basisgewichte, Zufallsströme und Trainingsbudgets, exakt 320 Trainingsepisoden/48 neue Jitter-/Dropout-Proben je Arm. 720 Arme, 230.400 Trainings- und 34.560 Holdout-Episoden, geschätzt 3.179.520 Ticks; tatsächliche Ressourcen vor Start prüfen. Die Kontrollen bekommen die jeweils armbezogene Reward-Multimenge; keine nach Testdaten ausgewählte Konfiguration.

Technische Voraussetzung: nativer Lernmaskenvertrag mit unveränderlichen Kanten-IDs, explizitem Lernstatus, exakten negativen Kontrollspuren und Checkpoint-/Restorevertrag. Keine nachträgliche Rücksetzung bereits veränderter versteckter Gewichte als angebliches Einfrieren. Standard-Lernpfad unverändert. GUI zeigt echte Maske, tatsächliche Gewichtsänderungen und Signale. Kein zusätzliches symbolisches Ausgabegatter. Nicht einfach negative Synapsengewichte einsetzen: das aktuelle synaptische Primitive begrenzt Gewichte auf nichtnegative Werte; native inhibitorische Ausführung muss separat nachgewiesen werden.

## Abnahme vor dem Lauf konkretisieren

Primäre Einheit Seed, vorab definierte XOR-Kontraste für Lernmaske und Abstentionsfeedback, Holm-Korrektur über festgelegte primäre Vergleichsfamilie. Hauptziel weiterhin >90 % je Lernerseed und Aufgabe, Learning-Off <50 %, Random-Labels <60 %, alle Reizvarianten und Kontrollen. Sekundär: erwartete vs unerwartete Koinzidenzspikes, Gleichstände, bedingte Genauigkeit, Gewichtsverteilung und Trainingsepisoden, mit getrennten absoluten und relativen Kriterien. Kein posthoc Auswahl-/Bestätigungsbias; ein späterer Bestätigungslauf braucht neue Seeds. Abbrüche bei defekter Messkette, Ressourcen- oder Source-Vertragsbruch, ungültigen Events; alle negativen Rohdaten erhalten.

**Status: fachlich und technisch noch zu präzisieren, keine Registrierung, kein Run, keine DATA/EVID oder menschliche Freigabe.** Priorität nach abgeschlossener laufender D03-Diagnose und gezielten technischen Maskentests.
