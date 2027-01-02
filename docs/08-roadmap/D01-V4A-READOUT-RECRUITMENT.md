# D01-V4a – prospektive Rekrutierung des nativen Readouts

Stand 02.01.2027, vor formaler Ausführung. Diese Definition ist ein neuer, ergebnisoffener Versuch; sie ändert D01-V3 nicht. Keine EVID-Freigabe. Quellvertrag: `src/research/d01_readout_recruitment_plan.py`, kanonischer SHA-256 `ebece0554e138ed134113c3faa68b28957a3c06d5bdd3a976cb61fc7b4350648`.

## Frage und Versuchsgrenze
Erhöht ein vorab festgelegtes längeres Lernbudget die zuverlässige Rekrutierung nativer AND-Ausgaben bei unverändertem Originalgraphen und kontrollierter XOR/OR-Funktion? Das ist ein Test nativer Reward-Modulation in einer fest konstruierten Merkmalsbasis, nicht autonomer Strukturbildung, allgemeiner Intelligenz oder CUDA-Lernparität.

## Fester Aufbau
- 38 Neuronen, 224 Kanten, 96 plastische Ausgabekanten; 128 Sensorkanten bleiben unverändert. V3-Membran, Synapsen- und Reward-Parameter einschließlich negativem Gleichstand bleiben fest.
- 12 neue Seeds 41401–41412; kollisionsfreie lokale Metadatenprüfung wird vor Freeze separat gehasht. Keine Ersetzung. 80 vs. 160 balancierte Epochen, exakt gleiche ersten 80 Stimulus- und, bei learn/off/zero, native Rohzeilen; random-label/Yoke separat pro Budget, vollständig balanciert bzw. exakt dosisgematcht.
- AND, OR, XOR und fünf Bedingungen learn, learning-off, zero, yoked und random-label. Kein Target im Forward-Pfad. Zwei gepaarte Holdouts A und B, je 48, identisch in beiden Budgets und ohne Reward, Exploration oder Lernupdates; bekannte Wahrheitstabellenzeilen, neue Timing- und Ausfallmuster.
- 360 Arme, 172.800 Trainingsepisoden, 34.560 Holdout-Episoden, insgesamt 207.360 Episoden × 12 native Ticks = 2.488.320. 4 GiB freier Host-RAM, 8 GiB freier Plattenspeicher, 2 h Höchstzeit. Bei Fehler/Stopp alle Teilmessungen erhalten; keine willkürliche Wiederholung, keine Selektion.

## Vorab festgelegte Auswertung
Primär 160 Epochen, A: je Seed und Aufgabe learn ≥44/48, off ≤23/48, random ≤28/48 und vier einseitige seed-gepaarte XOR-Kontraste gegen alle Kontrollen (exakter Sign-Flip, Holm 0,05). Alle Kriterien gemeinsam erforderlich. Sekundär AND lernen: A Abnahme der wirklich vollständig stummen Ausgaben, B Zunahme korrekter Ausgaben, je einseitiger seed-gepaarter exakter Sign-Flip, Holm-Korrektur separat über zwei Tests. Nicht mit Abstention bei Gleichstand verwechseln. Alle Scores, Rohspikes, per-row silence und Fehlerfälle aufbewahren. Nicht signifikant bedeutet nicht äquivalent.

## Engineering vor Lauf
Separater Quellstand, vollständige lokale Regression und exakte JUnit-Bindung; 6 unbewertete Sentinel-Fälle auf Seeds 61401/61402 mit je 12 Ticks, keinen Eingang oder 400.0 aktuelle Einheit an Ausgangsrail 0 bzw. 1 in Tick 0. Nur bei tatsächlich passender nativer Ausgabespur und unveränderten Gewichten. Seed-Check und vollständiger Plan in einmalig verbrauchbarem Freeze. Rohdatenrekonstruktion von Spike-IDs, Aktionen, Reward und sparsem Gewichtszustand mit erster/letzter nativer Replay, vollständiger Prefix-SHA-Vergleich. Nach Lauf unabhängige Nachzählung und begrenzte Interpretation bevor EVID möglich.
