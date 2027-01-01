# D03 – abgeschlossene, eng begrenzte positive Diagnose der Signalübertragung

**EXP-LOCAL-D03-GAIN-FIX01-20270101**, Thomas-PC, CPU, tatsächliche Ausführung 02.01.2027, 00:01:03–00:01:11 MEZ; Laufzeit 8,587 s. Source c29bba924ad179aa61e5390047adc3369c24672b, neuer einmaliger Freeze a0cc925c675fd709f116d3de16783eae045e89c550a39d1b115ab8080f94eb1f. Exakt unveränderter Protokollhash d38c3fabe00392e8e58915dd339040bbcac0ddcfeb48499e919dd8fc42478749; der frühere technisch ungültige Lauf bleibt [separat archiviert](../d03-gain-invalid-20270101/TECHNICAL-STOP.md). 2.929 lokale Tests bestanden, 75 dokumentierte Skips, null Fehler; neun lokale Vertragsprüfungen im Freeze verifiziert. Keine Remote-CI- oder Release-Freigabe.

2.640/2.640 Episoden, 42.240 native Ticks, 12/12 neue Kalibrierseeds, 264 Same-Engine-Replayzeugen und vollständige unabhängige Rohdatenauszählung reproduzieren das gespeicherte Aggregat. 24/24 bekannte vorverdrahtete Messkontrollen korrekt, 24/24 neutrale Kontrollmuster stumm. Learning-off und Sham: keine Trainingsgewichtsänderung, identische native Spuren bei gleichen Gains. Kein Reward/Lehrer/Gewichtsupdates im Probe-Fenster. Keine externe Replikation oder menschliche Ergebnisfreigabe.

## Präregistrierter diagnostischer Endpunkt (Gain 256)

Bei Gain 1: Learning-on 0/96 aktiv, 12/12 Seeds je 0/8. Bei Gain 256: Learning-on 96/96 aktiv, 12/12 Seeds je 8/8. Vorab festgelegt waren mindestens 9/12 Seeds mit mindestens 4/8 aktiven Ausgaben sowie p <= 0,05; exakter einseitiger Seed-Sign-Flip p = 0,000244140625. Alle vordefinierten Mess- und Kontrollbedingungen sind erfüllt. **Eine subthreshold beziehungsweise unterdimensionierte Signalübertragung ist damit als begrenzter Mechanismus gestützt.** Bei Gain 256 feuerten allerdings bei allen 96 Proben beide Ausgaben, auch in den Kontrollgruppen: keine Selektivität, kein Nachweis erfolgreichen Lernens am primären Endpunkt. Das Ergebnis beweist nicht, dass die Übertragung die einzige Ursache der ursprünglichen Nullmessungen war.

## Gesamte vorab festgelegte Gain-Leiter (je 96 Proben pro Arm und Gain)

| Gain | Learning correct / multiple / wrong / silent | Learning-off | Sham |
|---:|---|---|---|
| 1 | 0 / 0 / 0 / 96 | 0 / 0 / 0 / 96 | 0 / 0 / 0 / 96 |
| 16 | 92 / 4 / 0 / 0 | 0 / 0 / 0 / 96 | 0 / 0 / 0 / 96 |
| 64 | 7 / 89 / 0 / 0 | 0 / 2 / 0 / 94 | 0 / 2 / 0 / 94 |
| 128 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 |
| 256 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 |
| 512 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 | 0 / 96 / 0 / 0 |

Bei Gain 16 fiel ein **explorativ interessanter** Selektivitätsbereich auf: 92/96 (95,833 %) richtige Ausgaben im Lernarm, vier mehrfache, keine falschen eindeutigen und keine stummen; Learning-off und Sham beide 0/96 richtig, jeweils vollständig stumm. 9/12 Seeds 8/8, zwei Seeds 7/8, ein Seed 6/8. Gain 16 war Teil der vorher festgelegten deskriptiven Leiter, aber nicht primärer Wirksamkeitstest. Keine nachträgliche Auswahl als Bestätigung oder EVID, kein Vergleich mit unbeobachteter Menge anderer Gains. Der Befund ist eine begrenzte, beaufsichtigt erlernte Assoziation bei neuen variierenden Mustern derselben zwei Familien, kein autonomes Boolesches Lernen oder Transfer auf unbekannte Klassen.

## Nächster Schritt

Ein neuer, getrennt eingefrorener Bestätigungslauf mit unabhängigem Seedbereich, festem Gain 16, Learning-off, Sham, zufällig ausgewogenen Trainingslabels und Gewichtspermutation, gematchten Wellenformen und drei Reizstärken. Primärer Endpunkt und Mehrfachvergleich vor der Ausführung festschreiben, keine Auswahl des optimalen Gains nach diesen Daten. Bestehende GEN001-V2-Negativdaten, D01-Negativbefund und EVID17-retired unverändert. D03-Messanforderung erfüllt im engen diagnostischen Scope; wissenschaftliche Review durch den Autor bleibt offen.

Quellen: [Originalanalyse](original-run/analysis.json), [Freeze](original-run/frozen.json), [unabhängige technische Nachrechnung](D03-RECOUNT-FIX01-20270101.json), [Archivindex mit SHA256](archive-index.json). Klassifikation: lokaler **DATA-Kandidat zur Review**, keine EVID-Promotion.
