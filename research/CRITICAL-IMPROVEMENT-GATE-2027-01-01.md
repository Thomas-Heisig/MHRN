# Kritische Verbesserungsprioritäten: vom Apparat zum überprüfbaren Resultat
Arbeitsauftrag 2027-01-01. Kritik als Gegenhypothese, keine nachträgliche Anpassung von Erfolgskriterien.

## Korrekte Ausgangsbilanz
Das lokale Register enthält 19 EVID-Einträge zu fünf Claims. 01/03/05/07/09/11/13/15 betreffen dasselbe Restore-Protokoll EXP-DET-0001; 02/04/06/08/10/12/14/16 dasselbe Storage-Protokoll EXP-STOR-0001. 18 = interne Einzelneuronen-Konformitätsreplikation (drei Seeds), 19 = begrenzte topologieabhängige Propagation (64 Neuronen/246 Kanten, 20 Seeds), 20 = begrenzte zeitliche Erkennung (6 Neuronen, 120 Läufe, 20 Seeds). 17 retired (ungültiger Lauf). Das sind weder 19 unabhängige Entdeckungen noch null Evidenz. Unabhängige externe Replikation laut external_evidence_gate.json NOT_OBTAINED, die Claims sind begrenzt und teilweise inconclusive. V84 25% 240/240, 50% 0/240 ist positive und negative DATA, noch kein formaler eigener EVID-Eintrag. Der frühere A0-Teilabbruch 299/552 wurde durch einen getrennten exakten vollständigen Lauf mit 552/552 ergänzt; keine neue funktionale Lernbehauptung aus A0.

## P0: technische und wissenschaftliche Kernfunktion
- Gate-IR: pro Operation Präzisions-, Fehler-, NaN-, Rundungs-, Zustands-, Delay- und Synchronisationsvertrag. Fehlende CPU-Referenzen G_ATOM, G_HASH, G_SHUFFLE, G_SYNC zuerst semantisch spezifizieren und nur bei tatsächlichem Bedarf implementieren. Verifizierte CUDA-Lowerings stufenweise: einzelnes Gatter, Sequenz, Cluster, kombinierte Lern-/Zustandsdynamik. CPU-Referenz und GPU gegen identische Fixtures; bit-exakt nur bei semantisch gleicher arithmetischer Vertragsstufe, sonst vorab definierte Toleranz und separat diskrete Spike-Parität. Niemals aus CUDA-Auslastung neuronales Lernen ableiten.
- Funktionsnachweis: eigenständig gelerntes Boolean-/Sequenzproblem ohne Leckage als minimale Vorstufe. Danach ein etabliertes, vorab festgelegtes Task (z.B. SHD, Sequential MNIST oder Few-Shot), mit fixierten Seed-/Daten-Splits, vergleichbarem Budget, stärkster fairer Baseline, vorab festgelegtem Erfolgskriterium und sauberer Ablation. Negative Resultate führen zu begründeter Hypothesenrevision, nicht zum Hochstufen der Bewertung. Auswahl zuerst auf Validierungsdaten, einmalige Prüfung auf Holdout.
- Aktive Gesamtarchitektur: definierte Konfiguration pro Mechanismus, echtes Signalpfad-Instrumentarium, einzelne Hot/Cold/Modulator-/Astrozyten-/Dendriten-/LUT-Optionen isoliert aktivieren und Wirkung/Neutralität testen, erst dann kombinieren. Keine ungeprüfte Vollaktivierung und keine Parameterkombinatorik als Ersatz für mechanistische Hypothesen.

## P1: Ablation, Modularität, Replikation
- Sechs Varianten A–F der Gesamtarchitektur als prospektive Ablation nach stabiler Baseline; zusätzliche Paarungen nur begründet durch Hypothese/Validierung. Gemeinsames Ressourcenbudget und Kontext. Ergebnis kann auch "kein Vorteil" lauten.
- Entkopplung von Simulator-Core, Backend, Benchmarklabor, Forschungsdaten und Publikationspipeline über versionierte Schnittstellen und kompatible Manifeste (keine Aufweichung von Quellenbindung). Clean-Distribution und Research-Distribution auf gleicher Core-Version; Fremdprojekte reproduzieren Code ohne private Archive.
- Externe Wiederholung eines positiven und eines negativen Befunds: kleine reproduzierbare Pakete, Installation und Datenprüfsummen, erwartete Messgrößen ohne Ergebnissteuerung, gezielte Einladung nach Autorenfreigabe. Peer-Review nicht unterstellen.
- Bedienoberfläche und Wartbarkeit: eine zentrale funktionsbasierte Konfiguration, einfache Voreinstellungen und Profi-Modus, nur wirklich verfügbare Schalter; API- und Konfigurationsinventar mit explizitem Status, nicht alle Optionen gleichzeitig anzeigen. Physische Hardware, CPU/GPU/SSD und Softwareprüfung separat messen. Anstrengung an realer experimenteller Leistung messen, nicht der Zahl der Tests, Parameter oder Dokumente.

## Abnahme vor großem Modell und Veröffentlichungen
1. Gate- und Cluster-Parität, reale CUDA-Unterstützung wo verfügbar.
2. Kontrolliert gelernte Funktion mit reproduzierbarer Benchmark-Auswertung und transparenter Baseline.
3. Ablation, Stabilität, Generalisierung, tatsächliche Ressourcenmessung.
4. Externes Replikationspaket und dokumentierte unabhängige Prüfung.
5. Publikationsreife ausschließlich auf nachvollziehbaren Claims, DATA und EVID; keine Garantie, dass jeder Versuch positiv sein muss.

Verweise: [Externe Benchmarks R11](EXTERNAL-BENCHMARKS-2027-01-01.md), [Simulatorintegration R12](SIMULATOR-INTEROPERABILITY-2027-01-01.md), [Publikationsroadmap](PUBLICATION-ROADMAP-2027-01-01.md).

## Ergänzung: formaler Analysevertrag und externe Validierbarkeit

- Vor Datenzugriff präregistrieren: Hypothese und Falsifikationsschwelle, exakte Auswertung, Vorverarbeitung, Vergleichsgruppen, statistische Einheit (Seed/Lauf vs. korrelierte Trials), Stichprobenumfang/Power oder begründete Ressourcenwahl, Ausschlüsse, Abbruch, fehlende/zensierte Daten, Mehrfachtestkorrektur, Effektschätzer und Unsicherheit, Hash der Daten/Code/Config. Änderungen nach Beobachtung als explorativ und neue unabhängige Bestätigung getrennt. Outcome-Definition nicht nachträglich verschieben.
- Jede Versuchsserie benötigt vorab definierte **Positivkontrolle** (funktionierende Messkette), Negativ-/Null-Lern-Kontrolle und wo sinnvoll shuffled-cue/reward, timing-destroyed, random/majority Baselines. Wenn positive Kontrolle scheitert, Ergebnis als Instrumentierungsproblem/ungültig klassifizieren; kein Architektur-Schluss. GEN001-V2 bleibt als historisches negatives Ergebnis, nicht nachträglich verändert.
- **Echte externe Referenzdaten**: f-I-Kurven und Spike-Zeiten publizierter Modelle, mit validierten Einheiten, Parametern, Solver und Quellversion. Unabhängige numerische Ground Truth vor Skalierungsanspruch. Bit-exakte arithmetisch gleiche IR-Operationen und Sequenzen, Toleranzvertrag für Gleitkomma/Transzendenten; diskrete Spike-Parität separat.
- Benchmarkmetriken: Qualität, Laufzeit, Speicher, ggf. tatsächlich gemessene Leistung/Energie pro korrekt gelöster Aufgabe unter Zeitlimit; analytische Energieschätzung explizit getrennt. STEP/TEMPO als Referenz für standardisierte Benchmarkfamilien. Standard-LIF und stärkere faire Lern-Baselines, einzelne Komponenten und Kombinationen ablatieren.
- Falsifizierbare Integrationshypothese: Anti-Hebbian-Confidence plus referenzbasierte Index-Hierarchie verbessert ungesehene Few-Shot-Komposition bei gleicher Kapazität gegenüber separaten plastischen Pfaden; Effekt/Richtung und Mindestgröße vorab festlegen, Vergleich auch gegen deduplizierte Baseline.
- Positiver Replikationskandidat EVID-19 oder EVID-20 sowie negativer GEN001-V2; V84 separat als funktionaler Befund mit Grenzen. Jeweils eigenständiges, versionsgebundenes Code/Daten/Protokollpaket, Container/CLI und Reproduktionsanweisung, keine Ergebnismanipulation. Erst nach Freigabe außen informieren. Nicht jeden positiven Befund von einem externen Urteil abhängig machen, aber Anspruch und Evidenzgrenzen deutlich ausweisen.
- FAIR: NeuroML für Modellrepräsentation, PyNN für gemeinsamen Simulator-Subset; BIDS nur bei passenden empirischen Neuroimaging-/Elektrophysiologiedaten, nicht als universelles Modellformat. Offene tabellarische/strukturierte Daten mit Schema, Einheiten, Provenienz und dauerhafter Versions-ID.


## D01-Abschluss: nächste überprüfbare Grenze

Der vorregistriert abgegrenzte D01-Lauf ist abgeschlossen, aber die Funktionsabnahme nicht erfüllt: 50 % richtige, 50 % unentschiedene native Ausgabe. [Originaldaten und begrenzte Interpretation](reports/d01-native-local-20270101/TECHNICAL-SCIENTIFIC-REVIEW.md). Eine separate Diagnose von Koinzidenzselektivität und Ausgangskonkurrenz ist nun wichtiger als höhere Skalierung. Kein nachträgliches Verändern der Schwelle, kein EVID- oder Release-Upgrade.


## D03: positive enge Mechanismendiagnose und neue Bestätigung

[Abschlussbericht 02.01.2027](reports/d03-gain-diagnostic-fix01-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md): Messkette korrekt, primärer Gain-256-Aktivitätskorridor bestätigt, explorativ Gain-16-Selektivität 92/96 vs 0/96 beide Kontrollarme. Nächster priorisierter Schritt ist bewusst unabhängige Bestätigung bei festem Gain 16 mit neuen Seeds, gematchten Störreizen und Random-Labels-/Gewichtspermutationskontrolle. Kein nachträgliches Verändern der ursprünglichen Schwellen oder Claim-Eskalation.
