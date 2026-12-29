# MHRN: zwei native neuronale CPU-Logikgatter

**Status: nichtkanonischer, unabhängiger Engineering-Demonstrator, keine wissenschaftliche Evidenz.**

Die Programme benutzen unveränderte native MHRN-Klassen (`NeuralNetwork.step`, `NeuronConfig`, `SynapseConfig`, `LearningEngine`) des exakten Integrationsentwurfs 55f7fa51b23dcf9e85d4cd9872ac7d9119db8444. Die ursprünglichen Messungen entstanden isoliert außerhalb des Repositorys; diese Beispielskripte und Tests sind ihre wiederverwendbare Fassung. Sie verändern keine registrierten Experimente, keine Forschungsfragen, keine Veröffentlichungen, keine Release- oder Scientific Gates. Keine GPU, keine Hardware- oder Bewusstseinsbehauptung.

## Ergebnis

| Verfahren | AND (144) | OR (144) | Aussage |
|---|---:|---:|---|
| Fest verdrahtetes Gatter | 144 korrekt | 144 korrekt | Funktionierende native Schaltung |
| Getrennter Eingang/Ausgang | 144 Enthaltungen | 144 Enthaltungen | Keine erfundenen Antworten |
| Ausgangsleitungen vertauscht | 144 falsch | 144 falsch | Decoder folgt tatsächlich dem Ausgang |
| Native Teacher-Pairing-Plastizität | 144 korrekt | 144 korrekt | Gewichte durch native Reward-Eligibility erworben |
| Lernen aus | 144 Enthaltungen | 144 Enthaltungen | Keine Gewichtsänderungen |
| Sham, Eligibility vor Reward gelöscht | 144 Enthaltungen | 144 Enthaltungen | Keine Gewichtsänderungen |
| Gemischte Lehrerlabels | 99 korrekt, 45 Enthaltungen | 105 korrekt, 39 Enthaltungen | Klassenhäufigkeit erhalten, Minderheitsfall nicht gelernt |

36 Tests je Wahrheitstabellenzeile, drei verschiedene Störungsmuster-Seeds mit je zwölf Wiederholungen pro Zeile. Keine 144 unabhängigen Initialisierungsvorgänge im statistischen Sinn: jeweils gleichartige kleine Schaltungen, nur drei Gruppen von Episoden. Alle vier Kombinationen bereits in der Trainingsmenge vorhanden. Holdout bedeutet neue zeitliche Muster und Dropout, nicht bisher unbekannte Wahrheitstabellenkombinationen. Alle ausgewerteten Muster wichen von synchronen Trainingsmustern ab. Die ursprünglichen vollständigen Rohprotokolle befinden sich im getrennt ausgelieferten Engineering-Archiv `MHRN-Native-CPU-Logikgatter.zip` (SHA-256 `d12b9a318fa3f8fcef89079e90f0c9c46813ea2626b67391bb0e5493473038a4`), nicht in einem DATA/EVID-Verzeichnis. Die Beispielskripte erlauben die erneute Erzeugung vollständiger Spike-Traces und Enthaltungen. Keine nachträgliche Auswahl günstiger Läufe.

## Native Schaltung

- 22 LIF-Neuronen: A und B, jeweils 0/1-Rail mit je 4 Zellen; Ausgang 0/1 mit je 3 Zellen. 48 exzitatorische Synapsen; feste Verzögerung 1 ms. Keine zusätzlichen Eingänge oder Ausgänge. Die komplementären Rails sind eine explizit konstruierte Repräsentation und kein durch das System induziertes Symbol.
- 12 Ticks pro Auswertung. Nur die aktive Eingangsrail erhält Stromimpulse, 0–2 Ticks Jitter und höchstens eine ausgelassene Zelle je Rail. Ausgangszellen erhalten in der Auswertung niemals externen Strom. Frisches Netzwerk pro Episode, Gewichte unverändert.
- Der Decoder zählt ausschließlich die tatsächlichen Ausgangsspikes: mehr Spikes in 0 ergibt 0; mehr in 1 ergibt 1; Gleichstand ergibt Enthaltung. Keine trainierte externe Ausgabeschicht; erwartete Wahrheitstabellenantwort dient nur der Auswertung.
- Die fest verdrahteten Gewichte 60/130 sind bewusst analytisch gewählt: bei LIF-Zeitkonstante 20 ms, Threshold 15 mV über Ruhepotential, 4 Zellen pro Rail genügt 130 je Leitung für einen, 60 je Leitung für zwei gleichzeitig aktive Rails. Jitter/Dropout wurden tatsächlich getestet.

## Native synaptische Akquisition

Die zweite Demonstration benutzt **für beide Gatter dieselbe Topologie** (jede 0-Rail führt zum Ausgang 0, jede 1-Rail zum Ausgang 1) und beginnt in allen 48 Synapsen bei null. Diese Schaltung ist eine starke vorgegebene induktive Architektur. 20 Epochen mit allen vier Kombinationen je Initialisierung/Variante, randomisierte Reihenfolge (Train-Seeds 3101/4701/8901), simultane Eingangsspikes bei t=0 und Lehrerausgangsimpuls bei t=4. Danach genau ein positiver skalarer Reward über die bestehende MHRN `LearningEngine` (eligibility=true, reward learning rate 3,65, pair-STDP direkte Gewichtsänderung aus). Keine externe Gewichtsfit-Funktion. Frischer Zustand je Episode; nur interne, tatsächlich aktualisierte Synapsengewichte werden übernommen. Pro regulärem Training 1.440 native Reward-Gewichtsaktualisierungen. Endgewichte: ca. 62,79 für die Koinzidenz-Rail und ca. 128,17–129,04 für die Einzelrail.

**Wichtig:** Das ist überwachtes Teacher-Pairing, nicht autonome Belohnungs-/Fehlerfindung. Die Sollantwort wird während des Trainings durch einen Lehrerausgangsimpuls eingeprägt. Sie wird beim Test weder als Eingang bereitgestellt noch an den Decoder übergeben. Im Kontrollarm werden Lehrerlabels epochengenau gemischt (gleiche Klassenhäufigkeit, gleiche Trainingsreihenfolge); das führt bei der jeweiligen Minderheitsklasse vollständig zu Enthaltung. Der 0/1-Rail-Verbindungsplan selbst wird nicht gelernt. Diese Konstruktion kann XOR nicht ohne zusätzliche verborgene nichtlineare Struktur lösen. Der nächste wissenschaftlich saubere Schritt ist eine eigenständige, prospektiv genehmigte Aufgabe mit exploratorischen Aktionen, ausschließlich skalarer Rückmeldung ohne zielgerichteten Lehrerstrom, eingefrorenem Decoder, symmetrischer nicht vorcodierter Anfangstopologie und unabhängigen Initialisierungen. XOR getrennt registrieren, erst nach akzeptiertem AND/OR-Autonomie-Befund.

## Reproduzieren

Die ursprüngliche Engineering-Messung lief unter Python 3.12.16 auf dem oben genannten exakten Entwurfsstand. Diese integrierte Fassung meldet den **tatsächlich ausgeführten Commit**, den Git-Dirty-Status (oder null bei fehlendem Git) sowie ausgewählte native und Beispiel-Dateihashes; dies ist keine vollständige Scientific Source Freeze. Bitte vom Repository-Stamm mit der vorhandenen MHRN-Entwicklungsumgebung starten; Ausgabeziele außerhalb des Repositories wählen.

```sh
python -m scripts.examples.native_logic.native_logic_gate > /tmp/native-fixed.json
python -m scripts.examples.native_logic.native_pairing_attempt > /tmp/native-paired.json
python -m pytest -q tests/test_native_logic_gate.py
```

Acht Regressionstests bestanden im ursprünglichen isolierten Engineering-Paket; beide vollständigen Rohprotokolle waren bei Wiederholung byte-identisch. Die ursprünglichen SHA-256-Werte lauten `412b20213c65c11266c8b1443970a1ecc1134dda80eda3cd7f5d413b81e7118c` und `1b29fc391e7c733de666fae14c58b6e8cd61b87f8b5c2b2b701c5e712e6dd28a`. Diese beziehen sich auf die ursprüngliche Dateiform (mit hart gebundenem Vergleichs-Commit). Neu generierte Identitätsfelder können sich ändern; deshalb nicht den gesamten ursprünglichen JSON-Hash mit einem neueren Checkout gleichsetzen. Vergleiche stattdessen die tatsächlichen Spike-Traces, Gewichte und Ergebnisse. Keine vollständige MHRN-CI- oder Scientific-Release-Freigabe durch dieses Beispiel.
