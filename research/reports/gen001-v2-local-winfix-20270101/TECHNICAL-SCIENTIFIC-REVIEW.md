# GEN001-V2 – Abschlussbericht: gültiger negativer Funktionsbefund

**EXP-LOCAL-GEN001-V2-WINFIX-20270101** · Thomas-PC (Windows, CPU) · 1. Januar 2027, 17:26 MEZ

## Frage und Versuchsgrenze

RQ-GEN-001 / H-GEN-001-A: Lernt das native MHRN unter beaufsichtigter synaptischer Assoziation die exklusive Zielzuordnung neuer, teilweise überlappender Eingabemuster? Keine Aussage zu autonomem logischem Lernen oder biologischer Intelligenz. Vollständiger vorab geprüfter Plan unverändert, SHA-256 c302f2ff98848fda24eea43b04d0792ebb028ccb6f12619699fb0526a6e9d0ce. Der erste technisch ungültige Versuch mit null Messungen ist separat erhalten und wurde nicht überschrieben.

## Ausführung und Integrität

20/20 Seeds (95101–95120), je 195 Episoden mit 16 Ticks, insgesamt 3.900 Episoden und 62.400 native Ticks; 0 ungültige oder nicht ausgeführte Seeds, 134,777 s Gesamtlaufzeit. 16.616.745 Byte Rohdaten; 100 von 100 in der Abschlussquittung ausgewiesenen Dateien unabhängig hashverifiziert. Eigene Daten-Nachauszählung aus den beobachteten nativen Spike-IDs stimmt mit dem gespeicherten Aggregat überein. Kein Lehrer, Reward oder Gewichtsupdates in den eingefrorenen Evaluationsphasen. Quellstand 578d5954, aktuelle CI 53163028198, vertrauenswürdige Aktualisierung 53164384515, Gate A 22/22, B 24/24, C 17/17; 2.793 Tests, 0 Fehler, 70 übersprungen.

## Vorab definierte Ergebnisse

| Reizstärke | Baseline | Lernen an | Lernen aus | Sham |
| --- | ---: | ---: | ---: | ---: |
| 0,85 | 0/160 | 0/160 | 0/160 | 0/160 |
| 1,00 | 0/160 | 0/160 | 0/160 | 0/160 |
| 1,15 | 0/160 | 0/160 | 0/160 | 0/160 |

Alle 480 Holdout-Ausgaben je Bedingung blieben inaktiv (keine falschen oder mehrfachen Spikes). Ziel: je Klasse und Reizstärke mindestens 75 % korrekt sowie mindestens 12,5 Prozentpunkte Gewinn gegenüber Baseline und beiden Kontrollen. Ergebnis: 0 %, Gewinn 0 Prozentpunkte. Auch alle 120 Validation-Episoden und 20 gesehenen Diagnosemuster je Lernarm blieben ohne Ausgabe. Beide Familien unabhängig 0/80 je Stärke. Der vorab definierte deskriptive Benchmark ist **nicht erfüllt**. Alle sechs bedingten Sensitivitätsvergleiche ergeben 1,0; keine bestätigende statistische Inferenz aus den festen Seeds.

## Was trotzdem funktioniert

- 20/20 Learning-on-Seeds änderten native synaptische Gewichte; 480 tatsächlich empfangene Rewards, 3.840 Gewichtsupdates. Die Sham- und Learning-off-Gewichte blieben exakt 0,05.
- Finales mittleres Gewicht im Lernarm 0,232499 (Maximum 0,518240, Minimum 0,05). Alle 480 Trainingsepisoden je Lernarm zeigten erwarteten Zielspike unter Lehrerreiz; dies ist keine selbst gelernte Ausgabe.
- Im Learning-on-Holdout wurden exakt sechs native Eingangsspikes je Episode beobachtet (2.880 insgesamt); sie führten zu keinem Ausgangsspike.
- Nachgelagerte Diagnose, nicht vorab definierter Endpunkt: sämtliche 600 Learning-on-Evaluationsspannungsverläufe unterschieden sich gegenüber der zugeordneten Baseline (maximale beobachtete Differenz 1,453228 mV), während beide Kontrollverläufe je 600/600 exakt übereinstimmten. Das zeigt, dass Gewichtsänderungen die gemessene Spannungsdynamik beeinflussen. Die maximale beobachtete Zielspannung in den Learning-on-Holdout-Episoden war -67,805 mV, während der eingefrorene Izhikevich-Spikeschwellwert 30 mV ist. Keine Rekonstruktion unbeobachteter Pre-Reset-Spannung, keine biologische Kalibrierung.

## Bewertung und nächster sinnvoller Schritt

Gültiger negativer Funktionsbefund: die Lernregel verändert synaptische Gewichte und wirkt auf Ausgabespannungen, die getestete Zielzuordnung erreicht aber weder die Ausgangsschwelle noch die festgelegte Generalisierungsleistung. Das widerlegt nicht allgemein die Möglichkeit von Lernen, zeigt aber konkret die fehlende funktionale Reizübertragung im festgelegten Aufbau.

Eine getrennte prospektive Kalibrierreihe sollte auf neuen Kalibrierseeds die Übertragungsstärke, aggregierte Eingangsdosis, Membran-/Ausgabeschwelle und zeitliche Integration systematisch prüfen, mit Lern-off/Sham/Lehrer-frei-Kontrollen. Die Auswahl der Kalibrierparameter muss vor dem neuen, getrennten Holdout-Freeze erfolgen. Keine Änderung oder Wiederholung der hier abgeschlossenen Bedingungen.

Die wissenschaftliche Interpretation ist **zur menschlichen Review offen**, kein automatischer EVID-Eintrag, keine unabhängige externe Replikation. Dieser Bericht und die separate unabhängige Rohdatenauszählung sind durch KI-Assistenztätigkeit entstanden; tatsächliche Entscheidung des menschlichen Reviewers folgt gesondert. Alle Originalartefakte einschließlich Fehler-/Worker-Protokolle und lokaler Autorisierungsbelege werden ausschließlich in diesem lokalen Archiv gesichert.
