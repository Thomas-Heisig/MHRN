# GEN16 – unabhängige Bestätigung der nativen beaufsichtigten Assoziation

**EXP-LOCAL-GEN16-CONFIRM-20270102**, Thomas-PC, CPU, 02.01.2027, 00:31 MEZ. Quelle `505e24c4f2bfc57c13cbe7089341791b73a5106c`; Freeze `1da3559bdfed30699f4ab544a3c7c5df343a7437cdb625409011e9288b181682`; vor Datenerhebung veröffentlichter lokaler Protokollhash `b3bd6666f04ac1c25d9fa57505b77f68dd764ad2d68fddf4b845925fe121e979`. [Vorab-Plan](../gen16-confirmation-proposal-20270102/PLAN.md), [Originalanalyse](original-run/analysis.json), [Freeze](original-run/frozen.json), [Rohdatenrecount](GEN16-RECOUNT-20270102.json), [SHA256-Archiv](archive-index.json).

## Endpunkte und Ergebnis

24 neue Seeds 95301–95324, 5.280 vollständige Episoden mit 84.480 nativen Ticks, zwei bekannte Familien und neue maskierte und zeitlich variierte Eingabemuster. Neuartige Teilmuster und alle drei Reizstärken wurden vorab definiert. Kein Lehrer, Reward oder Gewichtsupdate im Probe-Zeitfenster. Positiv-/Neutral-Kontrollen 48 + 48; 1.008 Same-Engine-Replayzeugen; vollständige unabhängige technische Auszählung und separate Seed-Level-Sign-Flip-Berechnung stimmen mit Originaldaten überein. Kein externer unabhängiger Autor.

| Bedingung | Richtig / 576 |
|---|---:|
| Learning-on | 562 (97,5694 %) |
| Learning-off | 0 |
| Sham-Replay | 0 |
| Random-Labels | 82 |
| Gewichtspermutation | 112 |

20/24 Seeds erreichten mindestens 22/24; 188/192 bei Reizstärke 0,85, 187/192 bei 1,00 und 187/192 bei 1,15. Alle vier exakten einseitigen gepaarten Seed-Level-Tests Holm-p 2,384185791015625e-7. Deskriptives Seed-Mittel 97,5694 %, t95%-Intervall 95,50–99,64 %. Sämtliche sieben vorab festgelegten Anforderungen erfüllt. Keine nachträgliche Auswahl günstiger Gruppen. Der primäre D03-Endpunkt (Gain 256, unselektive Aktivierung) wird nicht umgedeutet; Gain 16 wurde erst hier als unabhängiger konfirmatorischer Endpunkt eingefroren.

## Forschungsfragen

**RQ-GEN-001 / H-GEN-001-A – vorläufige positive, eng begrenzte Antwort:** In der gemessenen fest eingestellten Gain-16-Architektur verbessert reward-moduliertes lokales Lernen die exklusive native Zielzuordnung neuer Teilmuster zweier trainierter Familien klar gegenüber Learning-off, Sham, Random-Labels und Gewichtspermutation. Der ursprüngliche unveränderte GEN001-V2-Aufbau war 0/480; D03 begrenzte die Übertragungsdiagnose. Es ist kein allgemeiner Nachweis der Hypothese über weitere Parameter, Klassen oder Aufgaben. Der positive DATA-Kandidat steht zur menschlichen Review; kein EVID-Identifikator oder Statuswechsel zu answered.

**RQ-EVAL-002 / H-EVAL-002-A:** Relevanter ergänzender Befund für lehrerfreie eingefrorene Assoziationsproben; nicht die dortige exakt registrierte Vergleichsreihe, da die Reset-Kontrolle durch Random-Labels ersetzt ist. Separate Abnahme offen.

**RQ-CNS-116 / D01:** Unbekannte Aufgabenfamilien und autonome boolesche Funktionen wurden nicht getestet. Der D01-Negativbefund (50 % richtige, 50 % Gleichstände) bleibt unverändert. Kein Claim über Selbstorganisation, Denken, 5D-Überlegenheit oder vollständige CUDA-Lernparität.

## Technische Gültigkeit

Vollständiger lokaler Testlauf 2.933 bestanden, 75 dokumentierte Skips, null Fehler; Black/Ruff/mypy/Pyright exit 0. Vorherige lokale Regression 944331b2 hatte einen tatsächlichen Erstzugriff-Timeout der Geräteinventarisierung; korrigiert durch asynchrone begrenzte Read-only-Discovery (dfc3dd1e, 505e24c4). Originalfehlerlog und JUnit archiviert. Kein neuer Remote-CI- oder Release-Status behauptet.

**Klassifikation:** vorregistrierte lokale DATA-Bestätigung, AI-Rohdaten- und Methodikprüfung erfolgt, menschliche Autor-Review offen, keine neue EVID-Promotion. Geeigneter Kandidat zur begrenzten EVID-Entscheidung nach tatsächlicher Prüfung der Quelle, Daten und Aussagegrenzen.
