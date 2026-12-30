# Prospektiver nativer AND/OR-Versuch – **Entwurf, noch nicht durchgeführt**

Separater Develop-Engineering-Bereich. Kein Nachweis autonomen Lernens, kein
registriertes Forschungsexperiment, keine DATA/EVID-Ausgabe, keine Änderung an
Core, vorhandenen Experimenten, Gates, den historischen negativen
Matched-Rail-Scalar-Befunden oder veröffentlichtem Main.

## Konkrete Architektur und Grenzen

* Der 22-Zellen-LIF-Aufbau des nativen Beispiels bleibt, aber jede der 16
  sensorischen Zellen erreicht alle sechs Aktionszellen (96 native Synapsen).
  Jede Kante ist trainierbar. Keine heimliche fixierte Rail-Zuordnung.
* Identische Parameter und gepaarte zufällige Initialisierungen beider Aufgaben
  und aller Arme. 35–65 initiale Gewichte; ein Tick Kantenverzögerung; native
  Eligibility und LearningEngine, keine externe Optimierung. Das Ziel ist
  ausschließlich beim externen Aufgabenbewerter vorhanden.
* Explorationsstrom ist eine **modellierte interne Policy-Funktion**: sechs
  unabhängig gezogene Ströme 0–400, identisch verteilt auf alle Aktionszellen,
  am Tick 4; der Kernel erhält diese als Strominjektion, kein versteckter
  neuronaler Noise-Generator. Zufall unabhängig von Aufgabe, Sensorwert,
  Sollantwort und früherem Reward. Keine ausgewählte Aktionsrail, kein
  Lehrersignal. Erst nach 12 abgeschlossenen Ticks committed der feste native
  Spike-Count-Decoder (Gleichstand = Enthaltung); erst danach genau ein
  skalarer Reward +1 korrekt, −1 falsch, 0 Enthaltung.
* Der Test schaltet Exploration und Lernen aus. Enthaltung zählt als
  Fehlentscheidung und separat als Coverage-Verlust. Alle vier Eingabefälle
  sind im Training enthalten; Holdout prüft neue Jitter-/Dropout-Muster, nicht
  unbekannte Wahrheitskombinationen. Keine XOR-, Hardware- oder biologische
  Autonomiebehauptung.
* Persistenz bewusst episodisch: Netz und Eligibility werden pro Episode
  neu aufgebaut; nur tatsächlich native Gewichte, Initialisierungsseed und
  Episodenzähler bleiben. Hashbasierte getrennte RNG-Streams sind über den
  Zähler rekonstruierbar. Der JSON-Checkpoint beweist nur Fortsetzung auf
  Episodengrenzen, keine persistente Vollzustands-/Homeostasebehauptung.

## Vorab festzulegende Kriterien

Entwurf: 20 unabhängige gepaarte Startseeds 31001–31020 je Aufgabe; 20 Epochen
mit je vier Fällen, dieselbe Reihenfolge für alle Arme. Fünf Arme (scalar,
learning-off, zero, sham, yoked). Yoked verwendet die vollständige
gemischte Reward-Sequenz des Scalar-Arms desselben Seeds, erhält deren
Vorzeichen-/Nullhäufigkeit und Zeitraster, nicht Fall-/Aktionszuordnung.
Sham löscht Eligibility; learning-off arbeitet ohne Engine. Negative und
historische positive Kontrollen werden nicht überschrieben; majority
(75% analytisch) und reproduzierbare zufällige Baseline separat im Holdout.

Je Seed/Arm 48 Holdout-Fälle (12 pro Wahrheitszeile), getrennte Seeds 131001–
131020. Vorausberechnet 16.000 Trainings- plus 9.600 Holdout-Episoden, jeweils
12 Ticks (307.200 native Netzwerkticks, keine kanonische Ausführung).
Vorab im hashgebundenen Protokoll festgelegte technische Erfolgsgrenzen:
≥90% Makrogenauigkeit, ≥80% pro Wahrheitszeile, ≥90% Coverage **je** Aufgabe.
Inferenzeinheit ist der gepaarte unabhängige Initialisierungsseed (20 Paare),
nie die 48 korrelierten Holdout-Zeilen. Je Aufgabe sechs Vergleiche (vier
Negativarme und Mehrheits-/Zufallsbaseline): strikt positive mittlere
Seed-Differenz, strikt positive Untergrenze des paarweise über Seeds
gezogenen 95%-Bootstrap-Intervalls (10.000 Ziehungen, festgelegter Seed,
Ordnungsstatistik 249/9749) und einseitiger exakter Vorzeichentest
(Nullpaare ausgeschlossen, keine Verbesserung bei ausschließlich Bindungen),
Holm-Korrektur über alle zwölf Vergleiche bei α=0,05. Kein nachträglicher
Seed-Ausschluss, Optimieren oder Ändern der Schwellen. Vollständiger
prüfbarer Lauf ohne Erfüllung aller Kriterien: NO_SUPPORT. Fehlender,
mehrdeutiger, unvollständiger, nichtfiniter oder widersprüchlicher Rohbefund:
INCONCLUSIVE. Nur alle Bedingungen erfüllt: PASS_ENGINEERING_THRESHOLDS,
weiterhin ausdrücklich keine wissenschaftliche Evidenz.

Der getrennte, lesende Scorer imports keine Policy, keinen Simulator,
keinen Learner und keinen Decoder. Er rekonstruiert Wahrheitstabellenauswertung,
Seed-Zeitmuster sowie Exploration und Random-Baseline unabhängig,
prüft 200 vollständige Arme, 80 Trainings- und 48 Holdout-Zeilen je Arm,
native Ausgangsspike-Zählung/Commitment, Weight-Chain, skalaren
Reward nach Commitment, kontrollierte Reward-Sequenz und
vollständige Paare. Deklarierte Ergebnisfelder sind kein Beweis, sondern
werden gegen die Rohspikes und Sollwerte geprüft. Er liest Dateien und
druckt ein maschinenlesbares Ergebnis mit Eingabe-/Scorerhash; niemals
DATA/EVID oder automatisch wissenschaftlicher Gültigkeitsstatus.

Die kleinen Unit-Fixtures prüfen Struktur, keine Zielantwort in commit,
native Spike-Entscheidung, gleiche Explorationswerte unabhängig von
Sensorinput, Vorzeichen-Reward gegenüber Null/Sham/Off, Einzelreward nach
Commit, verlässlich episodische Wiederherstellung und gleiche Cases/Yoked-
Häufigkeiten. Damit ist lediglich die technische Schnittstelle verifiziert;
keine vollständige Akquisition wurde ausgeführt.

## Späterer kontrollierter Start

Erst nach separater Protokollprüfung und Nutzerfreigabe auf exakt
geprüfter, sauberer Develop-Kandidatenrevision sowie isoliertem Runtime-
Nachweis, unter vorhandener CPU-Prozessaufsicht (ein Worker, 4 GiB freier
RAM, 12 GiB RSS, 900 s, kein CUDA). Protokolldatei und Hash ausdrücklich
bestätigen; CLI verlangt exakten Git-Commit, einen neuen externen
Ausgabepfad und explizite nichtkanonische Bestätigung. Sie erteilt keine
wissenschaftliche Freigabe und schreibt nie ein Experimentmanifest in
DATA/EVID. Die Auswertung umfasst sämtliche Rohbeobachtungen und die
vorgeschlagenen Kriterien, erst nach unabhängiger Prüfung.

```sh
python -m scripts.examples.native_logic.autonomous_scalar_attempt \
  --confirm-noncanonical \
  --protocol scripts/examples/native_logic/prospective-autonomous-protocol-draft.json \
  --protocol-sha256 <approved-sha256> --expected-commit <reviewed-commit> \
  --output /external/unique-observation.json
```

Der Entwurf ist **keine Freigabe zum Starten**. Die spätere Beobachtung
bleibt ungültig für wissenschaftliche Evidenz; vollständige Ergebnisse
und negative Fälle werden getrennt geprüft.

Der Scorer wird **erst nach Abschluss** der getrennt genehmigten
Beobachtung von einer unabhängigen Person bzw. Prüfinstanz ausgeführt:

```sh
python -m scripts.examples.native_logic.score_autonomous_scalar   --observation /external/unique-observation.json   --protocol scripts/examples/native_logic/prospective-autonomous-protocol-draft.json   --protocol-sha256 <approved-sha256> --expected-commit <reviewed-commit>   --policy-source-sha256 <reviewed-policy-sha256>
```

Die Scorer-Tests verwenden ausschließlich synthetische, konstruierte
Rohprotokolle, inklusive Positiv-, Null-, Abbruch- und Manipulationsfällen.
Kein vollständiger neuronaler Trainingslauf ist dadurch erfolgt.
