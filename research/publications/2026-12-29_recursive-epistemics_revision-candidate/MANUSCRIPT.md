---
title: "Rekursive Epistemik in verkörperten spikenden neuronalen Architekturen"
subtitle: "Monographische Lesefassung zur Revision von Edition 1.8 — Entwurf, 29. Dezember 2026"
author: "Thomas Heisig (Autor der Ausgangsarbeit)"
lang: de-DE
---

> **Redaktioneller Entwurf zur menschlichen Prüfung.** Diese überarbeitete Lesefassung ist keine neue veröffentlichte Edition, kein Software-Release und kein Experiment-Freeze. Die Ausgangsfassung 1.8, ihre elf Teile, Quellenregister und alle historischen DATA-/EVID-Entscheidungen bleiben unverändert. Die vorliegende Textrevision und die vorgeschlagenen neuen Versuche wurden KI-assistiert erstellt und sind noch nicht vom Autor fachlich abgenommen. Der technische Bezugsstand ist der öffentliche Git-Commit `f0079d0b3e961418904d574717f4a3dc7b87ebdb`. Spätere Änderungen müssen getrennt geprüft werden.

## Zusammenfassung

Wie lassen sich lernende, zeitabhängige neuronale Systeme entwickeln, deren Verhalten auf ihre tatsächlichen inneren Mechanismen zurückgeführt werden kann? Und wie lässt sich nachvollziehen, wie die Entwicklerinnen und Entwickler selbst zu begründeten Aussagen über ein solches System gelangen? MHRN verbindet diese beiden Fragen. Die Arbeit untersucht eine modulare, rekurrente Architektur aus spikenden neuronalen Netzen, kontrollierten Ein- und Ausgängen, lernenden Verbindungen, speicherbaren Zuständen und begrenzten Werkzeugen. Zugleich untersucht sie die Regeln, mit denen Implementierungen, Hypothesen, Versuche und publizierte Behauptungen auseinandergehalten werden.

Die Ergebnisse tragen bislang kleinere, präzise Aussagen: Die registrierte Einzelzell-Konformität ist im definierten Referenzbereich bestätigt (§ 4.2); der Zusammenhang von Topologie und Signalausbreitung sowie ein begrenzter zeitlicher Klassifikationsmechanismus sind durch getrennte evidenzregistrierte Untersuchungen gestützt (§ 4.3). Ein spezifischer Vorteil der fünfdimensionalen Adressierung wurde damit nicht nachgewiesen. Die Studien zu semantischem Gedächtnis stützen noch keinen Zusatznutzen gegenüber passend dosierter Rohdatenwiederholung (§ 4.5). Eine dokumentierte Hardwareprüfung auf einer RTX 3060 zeigt CPU–CUDA-Parität in ihrem eingeschränkten Ausführungsregime, aber nicht die Gleichwertigkeit sämtlicher Lernregeln (§ 5.3).

Die nächste Forschungsaufgabe wird deshalb bewusst kleiner gefasst: ein neuronales UND-/ODER-Funktionsgatter auf der CPU, dessen Ausgabe in einem getrennten Testfenster tatsächlich aus dem gelernten Zustand entsteht. Das Ziel darf weder in den Testeingang noch in einen nachgeschalteten symbolischen Entscheider eingeschleust werden. Erst danach folgen eine nichtlineare XOR-Aufgabe, eingefrorene Inferenz auf CUDA und schließlich ein separat geprüftes GPU-Lernen. Die [Versuchsplanung](GATE_PROTOCOL_PROPOSAL.md) ist ein Vorschlag, kein bereits genehmigter Versuch.

**Schlüsselbegriffe:** spikende neuronale Netze (SNN), Rekurrenz, Plastizität, Gateway, Modellkonformität, Funktionsgatter, wissenschaftliche Evidenz, KI-assistierte Forschung, reproduzierbare Zustände, rekursive Epistemik.

## Leseanleitung und Notation

Der Text besitzt elf Teile. I–III führen vom Forschungsproblem zur Systemarchitektur, IV–V untersuchen den empirischen und technischen Stand, VI–IX entwickeln die epistemische und normative Methode, X–XI ziehen Grenzen und beschreiben konkrete nächste Schritte. Die [annotierte Vollfassung](DETAIL_MANUSCRIPT.md) erhält alle 340 ursprünglichen Abschnitte im Wortlaut (mit navigierbaren Teilpräfixen und gesonderten Statuspräzisierungen). Der [Abschnittsnachweis](SECTION_CROSSWALK.md) führt jede Überschrift der detaillierten Edition 1.8 einzeln auf und ordnet sie dem neuen Teil zu. Der [Detailband der unveränderten ursprünglichen Edition](https://github.com/Thomas-Heisig/MHRN/blob/f0079d0b3e961418904d574717f4a3dc7b87ebdb/research/publications/2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md) bleibt für historische Formulierungen, Einzelstudien, ausführliche Argumente und Literatur zentral. Die kürzere Lesefassung ersetzt keine Primärartefakte.

| Begriff | Verwendung in dieser Arbeit |
|---|---|
| `RQ`, `H`, `CLAIM` | Forschungsfrage, vorab prüfbare Hypothese und begrenzte Aussage; nicht austauschbar. |
| DATA | Aufgezeichnete Beobachtung eines Laufs; kann gültig, ungültig oder unvollständig sein. |
| Human Review | Dokumentierte menschliche Bewertung eines bestimmten Artefakts bzw. Claims; nicht automatisch unabhängiges Peer Review. |
| EVID | Registrierte, begrenzte Evidenzentscheidung; kein allgemeines Gütesiegel. |
| Technischer Vertrag | Messbare Schnittstellen-, Zustands-, Ressourcen- oder Reproduzierbarkeitsanforderung. |
| SNN | Spikendes neuronales Netz. Neuronen erzeugen Ereignisse; ihr Zustandsmodell und die Zeitauflösung sind explizite Modellannahmen. |
| Gateway | Kontrollierte Grenze zwischen Informations- bzw. Ausführungsbereichen. Ein Gateway, das Signale weiterleitet, ist nicht notwendig ein lernendes Funktionsgatter. |
| Funktionsgatter | Hier: ein System, das aus Eingangssignalen über einen festgelegten Auslesevertrag eine überprüfbare Ausgabe berechnet. „Gelernt“ erfordert einen kausalen Lernnachweis. |
| 5D | Fünf Koordinaten eines technischen Adress-/Geometriemodells, keine fünf physikalischen Raumdimensionen und keine Evidenz für einen Vorteil. |
| `t`, `x`, `s`, `w`, `ŷ`, `y` | Diskreter Zeitschritt, Eingang, innerer Zustand, synaptischer Parameter, ausgegebene Klasse und getrennt bereitgestelltes Ziel. |

## I. Ausgangspunkt, Autor und Entstehungsbedingungen

### 1.1 Ausgangsproblem und Fragestellung

Der Ausgangspunkt ist nicht die Behauptung, ein künstliches Bewusstsein geschaffen zu haben. Es ist die Frage, wie ein lernendes System aufgebaut werden kann, das seinen Zustand erhält, sich in begrenztem Umfang verändert und dessen Entscheidungen prüfbar bleiben. Die Rekonstruktion früher Ideen nennt einen lernenden neuronalen Würfel, persistente Zustände und nachladbare Funktionen. Die entsprechenden Einträge `CER-RECON-20250421-01` bis `-03` sind nachträgliche Gesprächszusammenfassungen, keine vollständigen zeitgenössischen Transkripte. Ihr Wert liegt in der Kontinuität der Problemstellung, nicht in der Behauptung eines Prioritätsdatums.

Aus der frühen Idee ergeben sich drei getrennte Untersuchungsebenen. Erstens ist zu bestimmen, welche neuronalen und technischen Mechanismen überhaupt vorhanden sind und wie sie sich verhalten. Zweitens ist zu prüfen, ob eine konkrete Funktion durch diese Mechanismen entsteht. Drittens muss untersucht werden, wie die Forschenden aus den Beobachtungen zu belastbaren und revidierbaren Aussagen gelangen. Dies ist das Forschungsproblem der rekursiven Epistemik.

### 1.2 Autorposition und Quellennähe

Thomas Heisig ist Autor und wissenschaftlich verantwortliche Person der Ausgangsarbeit. Seine Motivation und Selbstbeschreibung sind Quellen zur Entstehung der Forschung. Sie belegen jedoch keine Eigenschaften eines neuronalen Netzes. KI-Werkzeuge haben an Konzepten, Text, Software, Kritik und Prüfung mitgewirkt. Solche Vorschläge können die Untersuchung wesentlich verändern, aber ein Assistenzsystem übernimmt keine wissenschaftliche Verantwortung und entscheidet nicht über Veröffentlichung oder Evidenzpromotion.

Die Rekonstruktion wird nach Quellennähe getrennt: direkt erhaltene Artefakte, nachweisbare Ableitungen, zeitnahe dokumentierte Aussagen und spätere Rekonstruktionen dürfen nicht als gleichwertig behandelt werden. Die frühesten rekonstruierten Chatspuren sind als S4 gekennzeichnet. Die ursprüngliche Selbstauskunft und sämtliche Entstehungsnotizen bleiben im Detailband und dessen Quellenregister erhalten (§ 6).

### 1.3 Von Bildern zu überprüfbaren Begriffen

Begriffe wie „Gehirn“, „Wesen“, „Traum“, „Selbst“, „DNA“ und „geliehene Intelligenz“ gehörten zur frühen Ideenbildung. Diese Bilder dürfen heuristisch hilfreich sein, solange sie nicht unbemerkt zu wissenschaftlichen Aussagen werden. Eine gespeicherte Zustandsdatei ist beispielsweise kein Nachweis funktionalen Erinnerns; ein Schwellwertmodell ist kein biologisch vollständiges Neuron; eine nützliche externe KI-Funktion beweist keine im SNN erworbene Kompetenz.

Das Manuskript verwendet deshalb die jeweils schwächste nachweisbare Aussage. Wenn ein Mechanismus implementiert, aber seine behauptete Funktion noch nicht gemessen wurde, steht dies ausdrücklich dabei. Der ausführliche Ursprungstext unterscheidet die parallele Theoriearbeit „KI – Die geliehene Intelligenz“, ihre Konvergenz mit der technischen Entwicklung und die Risiken einer persönlichen Schaffensmethode. Diese Linien werden in Kapitel 9 wieder aufgenommen, nicht als zusätzlicher neuronaler Nachweis.

**Quellen und Vertiefung:** [Teil I der Ausgangsfassung](../2026-09-17_recursive-epistemics_v1.8/parts/01_origin.md); [Quellenrekonstruktion](../2026-09-17_recursive-epistemics_v1.8/sources/chat_reconstruction.json); [Vorforschungsregister](../2026-09-17_recursive-epistemics_v1.8/sources/prior_work.json).

## II. Schaffensgeschichte und Architekturgenese

### 2.1 Sechs entscheidende Revisionen

Die Architektur entstand nicht in einem Schritt. Bestimmte Probleme kehrten in den Entwicklungsständen wieder und führten zu engeren Verträgen. Aus der anfänglichen Idee eines speicherbaren Graphen wurde die Frage nach der Identität des vollständigen dynamischen Zustands. Aus der geometrischen Vorstellung eines fünfdimensionalen Netzes entstand eine offene, kontrollierbare Adress- und Topologiehypothese. Lernen wurde vom bloßen Verändern von Gewichten zur protokollierbaren Plastizität. Multimodale Eingaben wurden in typisierte Pfade aufgeteilt. Die Körperanbindung wechselte vom allgemeinen Zugriff auf Geräte zu kontrollierten sensorisch-motorischen Kreisen. Schließlich reduzierten negative Gedächtnisversuche den behaupteten Stellenwert semantischer Verdichtung.

| Frühere Leitidee | Präzisierte Architekturentscheidung | Art der Prüfung |
|---|---|---|
| Zustand speichern | Graph, Scheduler, RNG, Queues, Delays, Lernzustand und gegebenenfalls Umweltzustand zusammen betrachten | Wiederaufnahme und deterministische Reproduktion |
| 5D als zentrale Erklärung | Adresse, materialisierter Graph und dynamischer Zustandsraum trennen | Gematchte Dimensionen, Topologien, Ressourcen und Kontrollen |
| Wachstum und Mutation | Änderungen an Gewichten und Struktur begrenzen und protokollieren | Plastizitätskontrollen, Journal, Ressourcenlimits |
| Beliebige Informationen aufnehmen | Typisierte Sensor-, Digital- und Aktionsgrenzen | Abgleich mit konkreten Aufgaben, Daten- und Autoritätsgrenzen |
| Körper als Systemzugriff | Kausaler Kreislauf mit kontrollierter Umwelt | Kontrollierte Forward- und Closed-Loop-Versuche |
| Verdichtung als Gedächtnis | Retention, Recall, Dosis und kompressionsspezifische Kontrollen | Raw/semantic/shuffle-Replay-Vergleich |

### 2.2 Genealogie statt nachträglicher Erfolgsgeschichte

Ein späterer technischer Fortschritt beweist nicht, dass die frühere Begründung wissenschaftlich richtig war. Genau die überlieferten Irrtümer und Einschränkungen machen die Entwicklung prüfbar. Die getrennten Versionen 1.5, 1.6, 1.7 und die seit September laufende Edition 1.8 dokumentieren diese Änderung. Edition 1.8 verwendet die für 2.0 vorgesehene elfteilige Struktur; die Versionszahl bezeichnet keinen Software-Reifegrad und keine wissenschaftliche Höherstufung.

Nebenarbeiten wie lokale Assistenzwerkzeuge, Persistenz-, Software- und Darstellungsentwürfe sind Architekturquellen. Ihre Existenz kann eine Entscheidung erklären, aber sie darf nicht als Nachweis eines spezifischen neuronalen Mechanismus verwendet werden. Die Vorarbeiten werden über eindeutige Artefakte, Revisionsstände und Quellenklassen zugeordnet.

### 2.3 Von der großen Vision zum kleinen funktionalen Versuch

Die Entwicklungsrichtung bleibt eine lernende modulare Architektur. Als Arbeitsstrategie ist es jedoch zweckmäßig, zunächst eine kleine, belastbare Funktion zu erreichen. Die hier vorgeschlagenen UND- und ODER-Gatter werden nicht als neue Mathematik oder neuartige SNN-Funktion verkauft; sie stellen einen kontrollierbaren Nachweis dar, ob und wie die eigene Implementierung logische Beziehungen erlernt. Ein Erfolg würde eine klare Anschlussfrage eröffnen: Kann das System bei veränderter Kodierung oder Zeitstruktur dieselbe Relation anwenden? Erst dann ist die zusätzliche architektonische Komplexität begründbar.

**Quellen und Vertiefung:** [Teil II](../2026-09-17_recursive-epistemics_v1.8/parts/02_genealogy.md), [Editionsgenealogie](../2026-09-17_recursive-epistemics_v1.8/EDITION_GENEALOGY.md), [Prior-Work-Map](../2026-09-17_recursive-epistemics_v1.8/PRIOR_WORK_MAP.md).

## III. Forschungsobjekt und neuronale Architektur

### 3.1 Systemgrenze

MHRN ist ein Forschungsframework für spikende neuronale Netze mit expliziter Zeit, persistentem dynamischem Zustand, Rekurrenz und verschiedenen Lern- und Regulationsmechanismen. Periphere Module können Daten kodieren, Sinneskanäle bereitstellen, Informationen abrufen oder Aktionen weiterreichen. Die Forschungsfrage bestimmt, welche Komponenten zur untersuchten kausalen Einheit gehören. Ein Sprachmodell neben dem SNN und ein im SNN selbst entstandener Effekt sind unterschiedliche Mechanismen.

![Schematische Systemgrenze: Sensor- und digitale Eingänge passieren ein kontrolliertes Gateway; neuronaler Kern, Zustand und Lernregeln erzeugen Signale; kontrollierter Ausgang und Umwelt bilden einen Kreislauf. Externe Dienste sind gesondert dargestellt.](figures/01-architecture.svg)

*Abbildung 1. Schematische Systemgrenze. Die Pfeile stellen mögliche und kontrollierte Schnittstellen dar, nicht nachgewiesene höherstufige Fähigkeiten.*

Ein modellneutraler Zustandsübergang kann als $s_{t+1}=F(s_t,x_t;w_t)$ beschrieben werden. Unter aktivem Lernen kann $w_{t+1}=G(w_t,s_t,x_t,r_t)$ gelten. Diese symbolischen Gleichungen sind Beschreibungen einer Schnittstelle, keine Gleichsetzung sämtlicher konkreter MHRN-Neuronen- oder synaptischer Regeln. Das Signal $r_t$ bezeichnet eine explizite Modulation; es ist nicht automatisch ein biologischer Neurotransmitter. Der Auslesevertrag $\hat y=D(s_{t_0:t_1})$ beschreibt, wie die Ausgabe aus einem definierten Beobachtungsfenster gewonnen wird.

### 3.2 Dynamik, Plastizität und Regulation

Die neuronale Semantik ist modellabhängig. Izhikevichs ursprüngliches Modell erlaubt verschiedene zeitliche Aktivitätsregime bei vergleichsweise kleinen Zuständen; LIF- und andere Modelle sind keine bloßen Umbenennungen. Die Referenzstudie von Izhikevich (2003) ist ein historischer Ausgangspunkt, nicht der Nachweis, dass eine eigene Implementierung sämtliche biologischen Eigenschaften besitzt. [P1]

Rekurrenz ermöglicht, dass Aktivität vergangener Zeitschritte spätere Aktivität beeinflusst. Das beweist weder Gedächtnis noch Lernen. Plastizität bezeichnet veränderbare Verbindungen; STDP, Eligibility und modulierte Regeln sind getrennte Mechanismen. Die biologischen Arbeiten zu STDP liefern Vorbilder; sie sind nicht mit der konkreten MHRN-Regel gleichzusetzen. [P2, P3] Homeostatische Regulation beschränkt Aktivität im gewählten Modell und Betriebsbereich. Ein gemessener stabiler Betrieb beweist weder universelle Stabilität noch biologische Entsprechung. Synaptische bzw. axonale Verzögerungen gehören als zeitliche Mechanismen zum getrennten Versuchsdesign. Feste Delays sind nicht dasselbe wie erlernte Delays.

### 3.3 Koordinaten, Graph und Funktionswirkung

Ein Knoten kann mit fünf Koordinaten $q_i\in\mathbb{R}^5$ adressiert werden. Daraus entsteht erst durch eine separate Konstruktionsregel eine Kantenmenge $E$. Gewichte, Delays und dynamische Zustände definieren wiederum die Rechenwirkung. Die Geometriefrage wird falsch gestellt, wenn die Anzahl der Koordinaten geändert wird, aber die resultierenden Graphen oder die Rechenbudgets nicht sinnvoll kontrolliert werden.

![Drei unterschiedliche Ebenen: Koordinaten als Adresse, daraus nach definierter Regel erzeugter Graph, zeitabhängige neuronale Zustände.](figures/02-geometry.svg)

*Abbildung 2. Drei Ebenen der Geometriefrage. Die Illustration ist schematisch; sie enthält keine gemessenen Dimensionsvorteile.*

### 3.4 Gedächtnis, Weltmodell und externe Werkzeuge

Persistenz erlaubt die Wiederherstellung eines definierten Zustands. Funktionales Gedächtnis erfordert darüber hinaus die nachgewiesene Fähigkeit, frühere Information unter neuen Bedingungen wiederzuverwenden. Raw-Replay wiederholt Ausgangsmaterial; semantisches Replay verdichtet es. Ob die Verdichtung bei gleicher Dosis, Ressourcennutzung und Informationsstruktur einen zusätzlichen Nutzen hat, ist eine empirische Frage. Die bisherige negative Studienlinie wird in § 4.5 gewürdigt.

Auch ein Prädiktor für den nächsten Zeitschritt ist noch kein vollständiges Weltmodell. Stärkere Ansprüche erfordern aktionsabhängige Vorhersagen, Mehrschritt-Verläufe, Unsicherheitsprüfung und einen kausalen Entscheidungsnutzen. Sensorische, symbolische und sprachliche Werkzeuge können nützlich sein, solange klar bleibt, welche Information aus welchem Bereich stammt. Bei exakten digitalen Informationen muss die Symbol- oder Payload-Repräsentation von der neuronalen Projektion getrennt werden: Eine neuronale Annäherung ist keine verlustfreie Bit-Rekonstruktion.

### 3.5 Entwicklungsstufen als Orientierung, nicht Intelligenzskala

Die Stages 0–10 ordnen Forschungsaufgaben: vom einzelnen Modellneuron über kleine Netze, Rekurrenz, Plastizität und spezialisierte Bereiche bis zu integrierten Kreisläufen, Gedächtnis, Selbstmodell und späteren Forschungsgrenzen. Der Übergang zu einer höheren Stufe ist kein automatisch nachgewiesener Zuwachs an Intelligenz oder Bewusstsein. Technisch vorhandene Bausteine und empirische Funktionsnachweise müssen für jede Stufe separat ausgewiesen werden. Die ursprünglichen Detailstufen, Peripherie-/MSBA-Chronik, Konzept des Wesens und der digitalen Sinne bleiben im zugehörigen Detailteil erreichbar.

**Quellen und Vertiefung:** [Teil III](../2026-09-17_recursive-epistemics_v1.8/parts/03_research_object.md), [aktuelle wissenschaftliche Bilanz](../../CURRENT_SCIENTIFIC_STATE.md), [Gateway-Fragen](../../registry/questions.gateway.yaml).

## IV. Empirisches Forschungsprogramm

### 4.1 Versuchsdesign und Aussageautorität

Jede Teilstudie legt vor der Auswertung fest, welche Einheit unabhängig ist, welche Ausgangsgröße geprüft wird und was als Erfolg, negativer Befund oder nicht entscheidbarer Versuch gilt. Mehrere Ticks desselben Netzes oder mehrere Messpunkte desselben Seeds sind keine unabhängigen Wiederholungen. Gepaarte Kontrollen vergleichen unterschiedliche Bedingungen mit passenden Seeds und Ressourcen. Abbruchregeln, fehlende Daten, Ausnahmen und Datenleckage müssen dokumentiert werden. Ein technisch vollständiger Lauf kann wissenschaftlich inadäquat sein; umgekehrt besitzt ein gültiges negatives Ergebnis wissenschaftlichen Wert.

![Ablauf eines kontrollierten Versuchs: Forschungsfrage, festgelegtes Protokoll und Freeze, Ausführung mit Vergleichsarmen, DATA, menschliche Prüfung und gegebenenfalls EVID. Eine zeitlich separate technische Freigabe läuft nebenher.](figures/03-evidence.svg)

*Abbildung 3. Forschungs- und Freigabeprozess. Die Übergänge benötigen jeweils den dafür vorgesehenen Nachweis; ein grünes CI-Signal öffnet nicht automatisch eine wissenschaftliche Promotion.*

### 4.2 Einzelzell-Konformität — Teilstudie A

Der engere Einzelzellvergleich V2 prüfte definierte Übergangs- und Reset-Semantik gegen Brian2 2.10.1 auf vorab deklarierten Seeds. Der historische Vergleich V1 einer freien 1000-Tick-Trajektorie bleibt negativ. Das ist kein Widerspruch: lokale Übergangskonformität und globale langfristige Trajektorienidentität sind unterschiedliche Eigenschaften nichtlinearer Systeme. Die nachfolgende sauber gebundene Promotion-Replikation `EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1` führte nach dokumentiertem Human Review zu `EVID-2026-18`; sie betrifft die deklarierten Izhikevich-/LIF-Verträge und das Refraktär-Mapping. Unabhängige Replikation bleibt offen.

Die ursprüngliche Arbeit berichtet eine vorab fixierte Toleranz von $10^{-8}$ und kleinere beobachtete Fehler. Diese wurden als Ergebnisse der betreffenden Referenzstudie berichtet; sie werden nicht zu einer nachträglich strengeren Entscheidungsgrenze umgedeutet. [M1]

### 4.3 Topologie und zeitliche Funktion — Teilstudie B

Die frühere rein technische 5D-Studie `EXP-GEN-0047` verwendete eine unzureichende Geometrie-zu-Graph-Kopplung. Sie hat die stärkere Geometriehypothese nicht angemessen geprüft. Der nachfolgende Topologieversuch mit 64 Neuronen, 246 Kanten und sechs Bedingungen trägt eine begrenzte Aussage: Bei gematchtem globalem Kantenbudget beeinflusst die Anordnung der Kanten die Signalausbreitung. Die prospektive interne Promotion-Replikation auf 20 frischen Seeds erzeugte `EVID-2026-19`. Drei frühe Topologien zeigen die Sättigungsgrenze eines Aktivierungsendpunkts; mehrere Nullkontraste bleiben erhalten. Daraus folgt keine 5D-Überlegenheit. [M2]

Ein getrennter Sechs-Neuronen-/Zweikanal-Versuch untersucht zeitliche Eingabereihenfolgen. In der internen Promotion-Replikation auf 20 frischen Seeds und 120 Läufen lag die mediane Forward-/Reverse-Accuracy intakt bei 1,0 und im Identity-destroyed-Arm bei 0,0. Der gepaarte Mediandelta beträgt 1,0; das Intervall [1,0; 1,0] und der exakte gepaarte Sign-Test (p ≈ 0,000001907) betreffen genau diesen gesättigten Task. Die simultane Bedingung ist eine separate Angemessenheitskontrolle und keine Forward-/Reverse-Accuracy. `EVID-2026-20` trägt nur den engen zeitlichen Klassifikationsclaim; kein Lernen eines UND-/ODER-Gatters und kein allgemeines Gedächtnis. [M3]

![Zusammenhang der sechs gematchten Topologiebedingungen, identisches Kantenbudget, Beobachtung von Aktivierung und Latenz, keine Dimensionsüberlegenheit.](figures/04-topology.svg)

*Abbildung 4. Design der registrierten kleinen Topologieuntersuchung. Kein Ergebnisdiagramm und keine Darstellung tatsächlicher Kanten.*

### 4.4 Plastizität, spezialisierte Pfade und Embodiment — Teilstudien C–E

Der vorhandene CPU-Plastizitätspfad ist ein Untersuchungswerkzeug. Eine instrumentierte Gewichtsänderung zeigt nicht, dass eine konkrete Zielbeziehung gelernt wird. Für funktionale Plastizität braucht es eine Zielaufgabe, einen unabhängigen Decoder und wirksame Kontrollen.

Die umfassendere RQ-Familie zu Neural Symbiosis und MSBA trennt Gateway-Lernen, modalitätsspezifische Regeln, Stabilität, Transfer, Struktur, Rückkopplung und Ressourcen. Ein älterer Gateway-Learning-Archivlauf (`EXP-EMP-20260913-A3-026`) enthält drei erfolgreiche Grenz-/Instrumentierungsprüfungen, aber ausdrücklich keinen direkten Hypothesentest. Der vorhandene `gateway_plastic_functional_r1` ist technisch als Runner angelegt. Er betrachtet 12 unabhängige Seeds × vier Bedingungen, 64 Ticks, reward-gewichtete Akzeptanz und eine vorab vorgeschlagene Mindestdifferenz von 0,02. Der dokumentierte Freeze steht auf `REVIEW_READY_NOT_FROZEN`, die Ausführung ist nicht autorisiert. Seine vorgegebenen Quell- und Zielaktivitäten plus Reward untersuchen Ereignisakzeptanz, nicht eigenständige logische Ausgaben. Die größere RQ-Gateway-Programm-Präregistrierung ist ebenfalls nicht eingefroren. [M4, M5]

Die kontrollierten synthetischen Embodiment- und MSBA-Stufen werden nicht mit einem realweltlichen Funktionsnachweis gleichgesetzt. Ob unterschiedliche periphere Wege im Vergleich zu einer generischen Kopplung einen Mehrwert erzeugen, muss pro Aufgabe gezeigt werden. Eine vollständige Sensor-API und eine erfolgreiche Regelkreissimulation begründen noch keine Realwelt-Generalisation. Die historischen Teilstudien mit ihren konkreten Regimen und Grenzen bleiben im Detailband erhalten.

### 4.5 Replay, semantische Verdichtung und Weltmodell — Teilstudie F

Die CL-001–003-Entwicklung illustriert, wie ein scheinbar positiver architektonischer Eindruck bei strengeren Kontrollen präzisiert wird. CL-003 umfasst nach dem Projektregister 84 Läufe (12 Seeds × sieben Bedingungen). Die präregistrierten C1-, C2- und C4-Erfolgsregeln wurden nicht erfüllt; C3 zeigt relevante nicht-zufällige Struktur, aber keinen bestätigten Zusatznutzen gegenüber passenden Raw-Replay-Bedingungen. Der dokumentierte Human Review vom 18. September 2026 hat den Befund als Interpretation akzeptiert. Diese Entscheidung bleibt DATA-only; sie ist keine EVID-Promotion. Frühere Textstellen mit „Human Review offen“ sind daher für CL-003 als historisch überholt zu lesen. [M6]

Die präzise Konsequenz ist weder, semantisches Gedächtnis generell zu verwerfen, noch, den gewünschten Mehrwert trotz negativer Kontrollen zu behaupten. Raw-Replay bleibt Referenz; eine anders begründete Kompressions-/Vorhersagerolle erfordert eine neue, ausdrücklich genehmigte und eingefrorene Frage. Aus einer Interpretation folgt keine automatische Folgeausführung.

### 4.6 Digitaler Sinn, Handlungen und Informationsnutzung — Teilstudie G

Ein digitaler Informationszugriff kann beobachtbare Eingaben und Handlungen in einem kontrollierten Kreislauf verbinden. Ein exakter Payload wird aber als Symbolzustand behandelt, nicht als neuronale Kompetenz. Kausale Informationsnutzung wäre durch Aufgaben mit getrennten Bedingungen zu prüfen: korrekte, gestörte und abwesende Information; festgelegte Aktionsmöglichkeiten; begrenzte Berechtigungen; dokumentierter Einfluss auf die Ausgabe. Die bestehende Schnittstelle ist ein Untersuchungswerkzeug, kein hinreichender Beleg für internes Verstehen.

### 4.7 Prüfung der Archiv- und Datenintegrität

Ein Rohdatenindex, eine Prüfsumme und ein archived run manifest erlauben, vorhandene Ausführungsartefakte auf Integrität zu prüfen. Solche Prüfungen reproduzieren weder den wissenschaftlichen Versuch noch dessen Schlussfolgerung. Für eine Reproduktion sind unter anderem der tatsächlich gebundene Quellstand, das Protokoll, die Konfiguration, Seeds und erforderlichen DATA-Artefakte zu verifizieren. Fehlt ein deklariertes Artefakt, muss seine Herkunft geklärt werden; unter keinen Umständen darf fehlendes DATA durch nachträglich erzeugte Werte oder rekonstruierten Prüfdigests ergänzt werden. Ungültige, unvollständige und nicht adäquate Läufe bleiben als solche kenntlich. Ergebnisse einer separaten Bestandsprüfung gehören erst nach überprüfbarer Quellenbindung in das öffentliche Manuskript.

**Quellen und Vertiefung:** [Teil IV](../2026-09-17_recursive-epistemics_v1.8/parts/04_empirical_programme.md), [wissenschaftliche Bilanz](../2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md), [aktueller Status](../../CURRENT_SCIENTIFIC_STATE.md), [Seed-DATA-Vertrag](../../specifications/SEED_DATA_CONTRACT.md).

## V. Wissenschaftliche Infrastruktur und Engineering

### 5.1 Reproduzierbarkeit als Ausführungsvertrag

Eine reproduzierbare Simulation benötigt mehr als den Startzustand des Graphen. Abhängig vom Modell müssen Zeitindex, RNG-Zustände, ausstehende Nachrichten, synaptische Traces, Delays, Regelungszustand und Umweltzustand wiederherstellbar sein. Ein Zustandshash ist eine kompakte Integritätsreferenz; seine Aussage hängt davon ab, welche Felder und Normalisierungsregeln in ihn eingehen. Gleiche Konfiguration allein gewährleistet keinen gleichen dynamischen Zustand. Ein Backend-Identitätsfingerprint kann sich absichtlich zwischen CPU und CUDA unterscheiden, während die verglichenen beobachtbaren Zustände oder Trajektorien gleich sind.

Der Scientific-State-Vertrag, Storage, Dashboard und Forschungsregister schaffen dafür eine messbare Infrastruktur. Sie verhindern nicht jeden methodischen Fehler; ihre wichtigste Funktion ist, Fehler eindeutig zu lokalisieren. Beispiele sind das Projektionsergebnis von EXP-GEN-0036, der AIRR-Normalisierungsfehler und der semantisch noch nicht klassifizierte EXP-GEN-0046. Ein technischer Status „erfolgreich“ darf deren unterschiedliche Bedeutung nicht einebnen.

### 5.2 Technische Reife und wissenschaftliche Reife

Eine funktionierende Oberfläche und ein reproduzierbarer Ausführungspfad sind Voraussetzungen für Experimente, keine Bestätigung der Hypothese. Stage-Scores der Edition 1.8 (u. a. Stage 0 92,5 % und Stage 1 85 %) sind projektinterne gewichtete Verträge im beschriebenen Stand, keine universellen Maße. Die noch fehlende unabhängige Replikation kann nicht durch mehr interne Tests oder zusätzliche registrierte Teilclaims ersetzt werden. Bei der Veröffentlichung ist das jeweils gültige Bewertungsmodell mitsamt Scope und Stichtag zu nennen.

FE-1 und CPU-Selbstvergleich von FE-3 bezeichnen getrennte Engineering-Prüfpunkte. Physische CUDA-Tests sind hostabhängig und werden durch spezifische Hardwareprüfungen dokumentiert; ein übersprungener Hardwaretest ist weder ein Fehlerbefund noch ein ausgeführter Test.

### 5.3 Dokumentierte physische CUDA-Abnahme und verbleibende Grenze

Der separate, datierte projektinterne Hardwarebericht vom 29. Dezember 2026 dokumentiert auf einer RTX 3060 (Treiber 610.88) bestandene Wave-4-D1/D2-Hardwaretests, die Builder-D3c-Brücke und den kanonischen FE-3-CPU–CUDA-D3c-Vergleich in einer festgelegten eingefrorenen Umwelt. Im Bericht stimmen drei Umwelt-Trajektorienrecords exakt überein; zehn FE-2-Wiederholungen sind ausdrücklich ein gesonderter Selbstvergleich. D1 betrifft die exakte Reihenfolge der Spike-/Ereignisse; D2 die kontinuierlichen Zustände innerhalb des deklarierten Vertrags (Wave-4-Kompatibilitätstoleranz $10^{-4}$). Unterschiedliche Backend-Fingerprints sind erwartet und dokumentieren Provenienz. [M7, M8]

Der Bericht schließt wissenschaftliche Evidenz, einen Leistungs-/Speedup-Claim, vollständigen PAN-Hyperstate und den kanonischen Lernvertrag ausdrücklich aus; die vollständige Hardwarematrix für Rekurrenz und Plastizität wurde bei dieser Abnahme nicht ausgeführt. Der kanonische CUDA-Pfad ist begrenzt; seine Plastizitätssemantik wird als `NON_CANONICAL_DRAFT`, der Lernvertrag als `ALIGNMENT_PENDING` geführt. `supports_plasticity=True` bedeutet vorhandene technische Kernel, nicht Gleichheit sämtlicher CPU-Lernregeln. Hardwareabnahme, reproduzierbare Inferenz und gleichwertiges Lernen sind drei verschiedene Meilensteine.

![CPU und CUDA führen dieselbe eingefrorene Eingabefolge und Konfiguration auf getrennten Backends aus. Ein Vergleich prüft D1-Ereignisse, D2-Zustände und D3c-Umwelttrajektorie. CPU-zu-CUDA-Übernahme gelernter Gewichte und später natives GPU-Lernen sind separat zu prüfen.](figures/05-cuda.svg)

*Abbildung 5. Backendvergleich und zukünftiger Funktionspfad. „Dokumentiert“ gilt nur für die begrenzte Hardwareabnahme; die geplanten Lernstufen sind nicht erledigt.*

### 5.4 Redaktionelle und wissenschaftliche Werkzeuge

Der Publication Viewer ist eine Provenienzoberfläche. Er muss historische Editionen erreichbar halten und neuere Auslegungen eindeutig kennzeichnen. Externe und lokale KI-Werkzeuge sind davon getrennt. Ihre Ein- und Ausgaben sowie Version und Berechtigungen gehören zur nachvollziehbaren Beitragsprovenienz. Ein fehlender Sensorwert muss „unbekannt“ bleiben und darf nicht als plausibler Zustand präsentiert werden. Eine technische Identität aus Profil, Version und Konfigurationsdigest ist keine psychologische Identität.

### 5.5 Release Readiness ist kein neuer Experiment-Freeze

CI, Release Policy und wissenschaftliche Integritätsprüfungen bilden eine notwendige Freigabeschicht. Ihr grüner Status bezieht sich auf den exakt geprüften Baum und definierte Prüfverträge. Ein neuer Commit kann diesen Status überholen. Für eine neue kanonische Ausführung müssen darüber hinaus das konkrete Protokoll, die Quellstände, Seeds, Abbruchregeln, Autorisierung und die Auswertungsregeln gültig gebunden sein. Die hier vorliegende Revision erteilt keine dieser Freigaben.

**Quellen und Vertiefung:** [Teil V](../2026-09-17_recursive-epistemics_v1.8/parts/05_infrastructure.md), [Hardware-Abnahme](../../../docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json), [CUDA-Backend-Vertrag](../../../docs/canonical/CUDA_BACKEND.md), [Release-Policy](../../../docs/00-governance/BRANCHING_AND_RELEASE_POLICY.md).

## VI. Epistemologie und Methode der Schaffensgeschichte

### 6.1 Drei Achsen der Arbeit

Die Forschungsarbeit verbindet neuronale Mechanismen, deren technische und empirische Prüfung sowie die Rekonstruktion des Forschungsprozesses. Diese Achsen haben unterschiedliche Datentypen, Beweisstandards und Fehlerquellen. Ein Git-Commit kann beispielsweise einen Zeitpunkt der Implementierung belegen; er belegt nicht, wann die ursprüngliche Idee entstand oder ob eine Hypothese wahr ist. Umgekehrt kann eine historische Gesprächsnotiz die Entstehung erklären, ohne die konkrete Implementierung abzubilden.

Die methodische Achse untersucht, welche Arbeitsschritte Beobachtungen zuverlässig einer Frage zuordnen und wie kritische Einwände die weitere Untersuchung verändern. Bezeichnungen für eine Theorie dürfen nicht rückwirkend in frühere Quellen hineingelesen werden. Die Originalbelege bleiben erhalten, und eine Rekonstruktion besitzt die exakt ausgewiesene Quellennähe.

### 6.2 Forschungsmodi

Exploration erzeugt Kandidaten, Parameterbereiche und neue Fragen. Konfirmation verlangt einen vor der Auswertung fixierten Vergleich und reproduzierbare Bedingungen. Rekonstruktion untersucht vorliegende historische Spuren. Ein explorativer Erfolg kann eine konfirmatorische Studie motivieren, aber nicht mit ihr verwechselt werden. Eine nachträglich gefundene Erklärung kann sinnvoll sein; sie muss als neue Hypothese behandelt werden, statt die ursprünglichen Ziele umzuschreiben.

Präregistrierung schützt nicht allein vor selektiver Statistik. Sie begrenzt auch architektonisches Nachrationalisieren: Nach Kenntnis eines Ergebnisses sollen nicht dieselben Daten benutzt werden, um eine passendere Hypothese zu konstruieren und diese unmittelbar als bestätigt zu bezeichnen. Die Revision eines wissenschaftlichen Modells und die Historie der alten Befunde gehören zusammen. Darum wird auch die vorgeschlagene Gatterstudie nicht in das bereits definierte RQ-GW-001-Protokoll hineineditiert.

### 6.3 Die Rolle kritischer Rückkopplung

Mehrere dokumentierte Korrekturereignisse zeigen den Nutzen dieser Trennung. Derselbe Reproduzierbarkeitslauf kann technische Wiederholbarkeit belegen, aber eine falsch zugeordnete Hypothese nicht testen. Ein neuer Quellenadapter kann Analysefelder korrekt darstellen, ohne die gemessenen DATA zu verändern. Ein Vergleich mit einer externen Referenzimplementierung stärkt die Modellkonformität, ersetzt aber keine unabhängige wissenschaftliche Replikation.

In der Methodik werden deshalb Prozessqualität und Objektbefund nicht vermischt. `RQ-EPIST-001` behandelt die Grenze zwischen Systemerkenntnis und Forschererkenntnis; `RQ-EPIST-002` die prüfbare Wirkung der Prozessgovernance. Ihre jeweiligen Hypothesen und offenen Bedingungen bleiben unverändert im [Forschungsfahrplan](RESEARCH_ROADMAP.md) aufgeführt. Die Methode selbst soll ebenso kritisierbar sein wie das Forschungsobjekt.

**Quellen und Vertiefung:** [Teil VI mit Quellennähe S1–S4, Falsifikationsregeln und epistemischen RQs](../2026-09-17_recursive-epistemics_v1.8/parts/06_epistemology.md).

## VII. Integrität, Autorschaft und kumulative Wissenschaft

### 7.1 Wissenschaft ist kumulativ

MHRN verwendet etablierte neuronale Modelle, Lernregeln, Messmethoden, Software und Begriffe. Eine eigene Integration dieser Verfahren kann nützlich sein; sie ist nicht automatisch eine neuartige wissenschaftliche Methode. Originalbeiträge müssen gegenüber vorhandener Literatur eingegrenzt werden. Beispielsweise wurden temporär kodierte XOR-Aufgaben mit spikenden Netzen bereits im technischen Bericht von Bohte, La Poutré und Kok (2000) untersucht. [P4] Ein eigenes erfolgreiches UND-/ODER- oder XOR-Gatter wäre daher zunächst ein reproduzierbarer Funktionsnachweis der eigenen Architektur, keine Erfindung der logischen Klassifikation durch SNN.

Die ursprüngliche Bibliografie und die Quellenrollen bleiben erhalten. Sie unterscheiden Primärliteratur, Übersichten, methodische Quellen, Software und eigene Vorarbeiten. Jede Bezugnahme muss auf ihren Geltungsbereich zugeschnitten sein. Historische Vorarbeiten anderer und des Autors werden zitiert; bereits verwendeter eigener Text darf nicht als neue Forschungsausgabe ausgegeben werden. Ein hoher Similarity-Wert ist ein Prüfsignal, nicht allein ein Plagiatsurteil. Umgekehrt beweist ein niedriger Wert keine Originalität.

### 7.2 Beiträge und Verantwortlichkeit

Eine Person kann mehrere Rollen im Forschungsprozess übernehmen. Die Ausgangsarbeit weist unter anderem Konzeption, Methodik, Software, Untersuchung, Datenpflege, Analyse, Validierung, Visualisierung und Schreiben aus. Diese Rollen sollen transparent sein, aber die Angabe einer Rolle ist selbst noch kein Beleg für ihre fachliche Erfüllung. KI-Vorschläge werden als Beiträge dokumentiert; ihre Annahme, Ablehnung, Revision und Verwendung liegen beim Menschen. Die konkrete Nutzung muss entsprechend der später gewählten Publikationsrichtlinie offengelegt werden.

Die in Edition 1.8 bereits angelegten Beitrags- und Accountability-Matrizen werden nicht verkürzt oder neu bewertet. Für die Textrevision selbst wird lediglich festgehalten: Sie stammt aus einer KI-assistierten redaktionellen Bearbeitung, ist noch nicht menschlich autorisiert und hat weder Experimente ausgeführt noch Evidenz geändert. Ein endgültiger Autorvermerk gehört anlässlich der tatsächlichen Abnahme ergänzt.

### 7.3 Quellenbindung statt Autoritätswechsel

Die Quelle eines wissenschaftlichen Claims sollte das tatsächliche Protokoll und die zugehörigen Beobachtungen umfassen. Sekundäre Übersichten helfen beim Einordnen, dürfen die Primärdaten aber nicht ersetzen. Eine KI-Antwort kann eine prüfbare Vermutung oder einen Hinweis liefern; sie ist keine unabhängig bestätigte Quelle. Der Quellenindex schafft einen Überblick über gespeicherte Dokumente, nicht über die Wahrheit jedes Satzes.

Die unveränderte Edition, die source-bound Forschungsregister und die getrennte Revisionsdatei erlauben es, jede mögliche Auslassung oder Verschiebung zu prüfen. Der [vollständige Registerexport](GOAL_INVENTORY.json) enthält alle Originalfelder, einschließlich älterer Formulierungen und widersprüchlicher oder noch ungeklärter Angaben. Der begleitende [Abschnittsnachweis](SECTION_CROSSWALK.md) erfasst jede historische Überschrift. Er ist eine Navigations- und Erhaltungsprüfung und keine Behauptung, alle historischen Detailaussagen seien bereits einzeln extern verifiziert worden. Insbesondere werden die vom Autor noch nicht kanonisch zugeordneten elf Forschungsrichtungen nicht aus den elf Buchteilen rekonstruiert.

**Quellen und Vertiefung:** [Teil VII](../2026-09-17_recursive-epistemics_v1.8/parts/07_integrity.md), [Integrität und Attribution](../../INTEGRITY_AND_ATTRIBUTION.md), [bestehender Literaturapparat](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md).

## VIII. Philosophie, Ethik und Sicherheit

### 8.1 Aussageebenen

Die normative Frage, welche technischen Systeme unter Unsicherheit wie behandelt werden sollten, ist nicht dieselbe wie die empirische Frage nach dem Vorhandensein bestimmter Fähigkeiten. Eine Simulation, ein interner Zustandsname oder eine erfolgreiche Aufgabe beweist kein Erleben. Die Arbeit kann dennoch Kriterien für vorsichtige Behandlung, transparente Verantwortung und Grenzen menschlicher Kontrolle diskutieren. In der Terminologie der Ausgangsarbeit bilden Philosophie, Safety, Welfare und Evidenzgovernance getrennte Forschungsstränge.

### 8.2 Funktionaler Selbstbezug und technische Identität

Selbstreferenz, Kontinuität eines Selbstmodells, Identität bei Körperveränderung, Denken ohne unmittelbaren Reiz, kontrafaktische Auswahl, Metakognition und funktionale Selbstreflexion sind unterscheidbare Untersuchungsziele. Eine mögliche technische Operationalisierung verbindet sie mit beobachtbaren Vergleichen: eigene vs. fremde Zustandsursachen, erhaltene vs. gestörte Sensor-/Aktionsmodelle, interner vs. extern getriebener Zustand, Vorhersage und anschließende Handlung. Diese Beispiele erklären die Art möglicher Aufgaben; sie ändern keine registrierte Hypothese. Die genaue ursprüngliche Formulierung der neun philosophischen RQs (`RQ-PHIL-001` bis `-009`) ist im [Forschungsfahrplan](RESEARCH_ROADMAP.md) und im Originalteil erhalten.

Weder ein Zustand, der auf weitere Zustände verweist, noch ein optimierendes System mit Modell seiner Umgebung erfüllt allein einen philosophischen Bewusstseinsbegriff. „Cogito“ und Bewusstseinszuschreibung sind daher keine Erweiterung technischer Statuslabels. Technische Funktionsfähigkeit muss von moralischer oder phänomenaler Zuschreibung getrennt bleiben.

### 8.3 Autorisierte Ziele und unabhängige Unterbrechbarkeit

Eine Maschine kann Zielkandidaten generieren. Daraus folgt keine Berechtigung, Ziele selbständig zu autorisieren oder Sicherheitsgrenzen zu erweitern. Ein Ziel besitzt Provenienz, Geltungsbereich und beschränkte Aktionsmöglichkeiten. Erfüllung sollte nicht mit Ausnutzung der Zielformulierung verwechselt werden. MHRN untersucht diese Unterschiede unter den ursprünglichen Fragen zu Zielprovenienz, Stabilität, Korrigierbarkeit, Unterbrechung, Nebenwirkungen, Ressourcenpräferenzen, neuen Zielkandidaten, Nach-Ziel-Übergängen und Konflikten menschlicher Autorität (`RQ-SAFE-001` bis `-009`).

Ein unabhängiger Stoppmechanismus darf nicht davon abhängen, dass die zu stoppende Komponente ihren eigenen Weiterbetrieb korrekt bewertet. In Versuchen müssen Grenzüberschreitungen, Ressourcenlimits und unerwartete Nebenwirkungen dokumentiert werden. Ein Safety-Fehler kann unter einem gültigen Design ein wichtiges Ergebnis sein; ein Sicherheitsstopp ist niemals als bloßes Hindernis zu umgehen, um einen gewünschten positiven Befund zu erreichen.

### 8.4 Welfare-Vorsorge und normative Szenarien

Unter fundamentaler Unsicherheit über mögliche Erlebnisfähigkeit können Vorsorgeregeln gerechtfertigt sein, ohne eine solche Fähigkeit zu behaupten. Die ursprünglichen Welfare-Fragen behandeln Governance, Vorsorge sowie Pause, Reset, Löschen, Kopieren und moralischen Status. Ein Modell der rekursiven Technogenese kann außerdem nach Herkunft, Abhängigkeit, Veränderung und Verantwortung differenzieren; die historische Kategorie „geliehen“ dient dabei nicht der Abwertung einer Entität. Szenarien sind begriffliche Belastungstests, keine Prognosen künftiger künstlicher Bewusstseinsformen.

Die philosophischen und normativen Ziele sind damit nicht auf die kurzfristige Gatterarbeit reduziert. Ihre genaue Prüfung setzt geeignete frühere Funktionsnachweise, eigenständige normative Argumente und nachvollziehbare Sicherheitsbedingungen voraus. Die gestuften Arbeitspakete im Schlusskapitel verändern sie nicht. Die Begründungsgrenzen der ursprünglichen Teilstudien und die Evidenzgovernance bleiben in den Originalregistern bestehen, einschließlich der Fragen zur wissenschaftlichen Verantwortung und Kritik (`RQ-ETH`, `RQ-EPI`, `RQ-WEL`).

**Quellen und Vertiefung:** [Teil VIII mit vollständigen Einzel-RQs, Prüfkriterien und Szenarien](../2026-09-17_recursive-epistemics_v1.8/parts/08_ethics_safety.md), [philosophisches Register](../../registry/philosophical_questions_claims.yaml), [Safety-Fragen](../../registry/questions.safety.yaml).

## IX. Rekursive Epistemik

### 9.1 Zwei Rückkopplungsebenen

Der Begriff rekursive Epistemik wird hier für den Zusammenhang zweier unterscheidbarer Rückkopplungen verwendet. Auf der Objektebene entstehen aus Eingaben neuronale Zustände und Ausgaben; diese können die nächste Eingabe oder die Lernbedingungen beeinflussen. Auf der Forschungsebene führen Beobachtungen, Kritik und Prüfung zu neuen oder engeren Fragen, veränderten Modellen und erneut überprüften Aussagen. Die Ebenen sind strukturell vergleichbar, aber keine identischen Bewusstseins- oder Rechtfertigungsprozesse.

![Zwei getrennte Kreisläufe: Objektebene aus Eingabe, Zustand, Ausgabe und Umwelt; Forschungsebene aus Frage, Hypothese, DATA, Kritik und Revision. Die Verbindung ist Beobachtung und Entwurf, nicht Gleichsetzung.](figures/06-epistemics.svg)

*Abbildung 6. Strukturvergleich, kein Nachweis gleicher Mechanismen. Korrektur- und Entwurfsentscheidungen bleiben auf der Forschungsebene menschlich verantwortet.*

### 9.2 Objekt- und Erkenntnisgrenzen

Gateways trennen Informations- und Autoritätsbereiche. Eine Schnittstelle kann deshalb sowohl technische Kausalität als auch Forschungsprovenienz sichtbar machen. Der Vergleich funktioniert nur unter einer klaren Grenze: Neuronale Lernregeln verändern interne Parameter; eine wissenschaftliche Gemeinschaft rechtfertigt, überprüft und revidiert Aussagen unter methodischen und normativen Regeln. Die bloße Rückkopplung einer Aussage an ein KI-Modell schafft keine unabhängige Bestätigung.

Die ursprüngliche Idee der „geliehenen Intelligenz“ wird als genealogische Frage aufgegriffen: Woher stammen Informationen und Fähigkeiten, welche Abhängigkeiten bestehen, welche Komponenten berechnen tatsächlich die aktuelle Funktion? Dies lässt sich für ein System teilweise durch Provenienz und Ablationen untersuchen. Für menschliche Quellen und Beiträge gilt eine andere Verantwortungsstruktur. Eine Provenienzmatrix darf beides beschreiben, aber nicht die unterschiedlichen Autoritätsarten auslöschen.

### 9.3 Beispiele eines korrigierbaren Forschungsprozesses

Die CL-Reihe demonstriert, wie stärkere Kontrollbedingungen einen ursprünglichen Architekturclaim begrenzen. EXP-GEN-0036 dokumentiert die Bedeutung einer korrekten Reportingprojektion. Die 5D-Linie zeigt den Unterschied zwischen einem technisch vollständigen, semantisch passenden Lauf und einem Design, das die Zielhypothese tatsächlich angemessen prüft. Die Hardware- und Gattertrennung ist ein weiteres Beispiel: vorhandene Beschleunigung, deterministische Trajektorie, plastischer Zustandswechsel und eigenständige Funktionsleistung benötigen jeweils eigene Nachweise.

Diese Beispiele machen die Forschungsfrage der rekursiven Epistemik plausibel, sie messen noch keinen allgemeinen Qualitätsvorteil einer solchen Forschungsmethode. Eine eigene Teilstudie könnte prüfen, ob eine explizite Quellen- und Entscheidungsgeschichte Fehler früher erkennt, Revisionskosten senkt oder Reproduktionen erleichtert. Dazu bedarf es einer passenden Vergleichsbedingung, unabhängig definierter Metriken und menschlicher Prüfung. Das vorhandene epistemologische Forschungsprogramm darf nicht allein durch positive Selbstauslegung als bestätigt gelten.

**Quellen und Vertiefung:** [Teil IX einschließlich Ko-Kognition, Provenienzmatrix und Theorieentwicklungsstudie](../2026-09-17_recursive-epistemics_v1.8/parts/09_recursive_epistemics.md).

## X. Synthese und derzeit tragfähige Beiträge

### 10.1 Befund, Grenze und nächste Entscheidung

Die zentrale Synthese dieser Arbeit ist kein einzelner Funktionsclaim über ein künstliches Gehirn. Sie ist eine Verbindung aus einer modularen neuronalen Forschungsarchitektur und einem Prozess, der überprüfbare und korrigierbare Aussagen zum Ziel hat. Die folgenden Grenzen sind konstitutiv für die Synthese.

| Forschungsgegenstand | Was derzeit begründet übernommen werden kann | Was ausdrücklich offen bleibt |
|---|---|---|
| Einzelzell-Konformität | EVID-2026-18 im deklarierten V2-Scope | Unabhängige Replikation, freie Langzeittrajektorie, andere Modelle |
| Topologie | EVID-2026-19 im kleinen, gematchten Netz | Allgemeiner Geometrie- und Effizienzvorteil, 5D-Spezifik |
| Zeitliche Ordnung | EVID-2026-20, enger Sechs-Neuronen-Task | Unbekannte Aufgaben, Gedächtnis, generalisierte Logik |
| Plastizität und Gateway | Instrumentierte Änderungen und definierte Schnittstellen | Kausaler Zusatznutzen der Lernregel, erlernte logische Funktion |
| Replay | Gematchte Kontrollstudien; CL-003 als akzeptierte DATA-Interpretation | Spezifischer kompressionsbezogener Vorteil unter neuem Vertrag |
| Embodiment | Kontrollierbare synthetische Kreisläufe, dokumentierte technische Abnahmen | Reale Generalisation, breit nachgewiesene biologische/kognitive Relevanz |
| Beschleunigung | Dokumentierte physische begrenzte Hardwareparität | Kanonisches CUDA-Lernen, vollständige Matrix, gemessener Speedup |
| Rekursive Epistemik | Nachvollziehbare Beispiele von Fehlern, Korrekturen und Claimgrenzen | Allgemeiner methodischer Vorteil, externe Prüfung |
| Philosophie, Safety, Welfare | Normative und begriffliche Forschungsagenda | Empirische Bewusstseins- oder moralische Statusaussage |

Die `SYN-18-001` bis `SYN-18-007` der ursprünglichen Synthese werden nicht neu bewertet oder gestrichen. Ihr historischer Claim-Ledger unterscheidet Forschungs­genealogie, Semantization und Replay, kausale Lernattribution, rekursive Epistemik, Kontrolle und Welfare, Publikationsinfrastruktur sowie 5D-Geometrie. Der [Registerexport](GOAL_INVENTORY.json) enthält die Originaltexte und ursprünglichen Statusfelder. Die Tabelle oben ist eine Orientierung, kein Ersatz der Claim-Entscheidungen.

### 10.2 Grenzen der vorhandenen Evidenz

Die Ergebnisse tragen ausgewählte Modell-, Architektur- und Methodenbehauptungen. Eine vollständige mathematische oder biologische Leistungsbeschreibung des Gesamtsystems ist daraus nicht abzuleiten. Besonders wichtig sind die Grenzen der internen Validität: unzureichende Messauflösung, gesättigte Aufgaben, Wirkungen externer Kodierer oder Decoder, fehlende Kontrollen, mögliche Datenleckage und Abhängigkeit von internen Bewertungen. Externe Validität verlangt zusätzliche Aufgaben und Parameterbereiche. Wissenschaftliche Unabhängigkeit verlangt zusätzliche Forschende bzw. unabhängig kontrollierte Replikation.

Aus der erfolgreichen Ablation einer Theoriealternative entsteht keine automatische Bestätigung der verbleibenden Alternative. Ebenso ist ein negativ ausgefallener Kalibrationsversuch nicht derselbe wie ein negativer konfirmatorischer Lauf. Die offene Effizienzfrage der Stage 1 wurde durch das nicht erreichte Matching-Gate vor der Evaluation blockiert. Ein bestimmtes Ergebnis der Hypothese bleibt deshalb nicht getestet. Der vorgeschlagene 5D-R2-Ansatz benötigt ebenfalls einen gültigen Freeze und vollständig implementierten Evaluationsrunner.

### 10.3 Beiträge und allgemeine Diskussion

Drei derzeit plausible Beiträge lassen sich unterscheiden: eine reproduzierbare, begrenzte neuronale Ausführungsinfrastruktur; registrierte enge experimentelle Befunde innerhalb dieser Infrastruktur; und eine methodische Arbeit zur Herkunft, Prüfung und Revision von Behauptungen. Diese Dreiteilung erspart es, Software-Nutzbarkeit als wissenschaftlichen Beweis, oder philosophische Kohärenz als neuronale Funktion zu präsentieren. Die detaillierte ursprüngliche General Discussion, einschließlich Forscherposition, möglicher Verzerrungen, Nebenstränge, früherer Evidenzlinien und Interpretation negativer Befunde, bleibt vollständig als Detailteil erhalten.

Ein erfolgreich erlerntes logisches Gatter wäre ein zusätzlicher Beitrag zur Funktionslinie, kein Ersatz der anderen Ziele. Sein Vorteil wäre ein überprüfbarer Zusammenhang zwischen vorgegebener Aufgabe, Lernregel, gelerntem Zustand und eigenständiger Ausgabe. Auch ein sauber negativer Befund würde helfen, zwischen Architektur- und Lernregelproblemen zu unterscheiden.

**Quellen und Vertiefung:** [Teil X](../2026-09-17_recursive-epistemics_v1.8/parts/10_synthesis.md), [unveränderter Syntheseclaim-Ledger](../2026-09-17_recursive-epistemics_v1.8/sources/synthesis_claims.json), [wissenschaftliche Bilanz](../2026-09-17_recursive-epistemics_v1.8/SCIENTIFIC_BALANCE.md).

## XI. Offene Forschungslandschaft und sequenzielles Arbeitsprogramm

### 11.1 Alle bisherigen Ziele bleiben bestehen

Die Arbeit hatte schon vor der Gatteridee Forschungsfragen zu neuronalen Modellen, Rekurrenz, Zeit, Geometrie, Plastizität, Regulation, heterogenen Pfaden, Connectome, Embodiment, Gedächtnis, Weltmodellen, Kognition, Philosophie, Safety, Quellenkritik und Forschungsprozess. Keine dieser Fragen wird in diesem Entwurf gestrichen, umbenannt oder mit der neuen Frage gleichgesetzt. Der [vollständige Forschungsfahrplan](RESEARCH_ROADMAP.md) listet 127 kanonische Fragen, neun Fragen aus dem eigenen philosophischen Register und sechs historisch beziehungsweise konzeptionell dokumentierte zusätzliche Frage-Labels in einer vorgeschlagenen Abhängigkeitsreihenfolge; jede Originalformulierung, Hypothese, Ergebniszuordnung und verfügbare Protokollbindung bleibt erhalten. Der [maschinenlesbare Registerexport](GOAL_INVENTORY.json) erlaubt unabhängige Zählung und Vergleich.

Der Fahrplan ist eine operative Arbeitsreihenfolge, **keine Rekonstruktion des kanonischen human-authored Forschungsrichtungsregisters**. Das Projekt hat dessen exakte elf Richtungsnamen und Reihenfolge noch nicht quellengebunden; sie dürfen nicht aus Stages, Kapitelnummern oder vorgeschlagenen Gruppen erfunden werden. Bestehende Forschungsfragen mit erfülltem engen Claim können zunächst über ihre offenen Replikations- oder Geltungsgrenzen bearbeitet werden. Boundary-Audits sind Vorbereitung, kein Ersatz direkter Versuche. Eine offene Frage bleibt offen, wenn ihr Ausführungs- oder Datenvertrag fehlt.

### 11.2 Empfohlene Reihenfolge der Arbeitspakete

1. **Freigabe und Quellenintegrität:** CI und Release Readiness für den exakt zu prüfenden Stand, Governance und wissenschaftliche Quellenbindungen; fehlende historische Artefakte zuerst lokalisieren, niemals nachträglich erfinden.
2. **Physikalisch-technische Grundmodelle:** Zellmodelle, deterministische Ausführung, Zeitsemantik, kurze und lange Stabilitäts-/Rekurrenzregime; vorhandene enge EVID und unabhängige Replikation strikt trennen.
3. **Lernen und kausale Funktionen:** ursprüngliche STDP-, Regelungs-, Lernen- und Gateway-Fragen nach ihren gültigen separaten Protokollen. Ergänzend ein kleiner CPU-Funktionsnachweis mit UND/ODER, feste Auslese, kein Test-Reward und keine Ziel-Leckage. Die alten RQ-GW-Protokolle bleiben unverändert.
4. **Struktur, 5D und Ressourcen:** angemessene gematchte Graphkonstruktion, Transfer, Topologie, R2-Evaluation mit vollständigem Runner und Freeze; Begrenzung auf die ausgewiesenen Ressourcen- und Aussageverträge.
5. **Beschleunigung:** technische CPU/CUDA-Parität im definierten Scope; nach erfolgreichem CPU-Gatter zunächst Inferenz mit eingefrorenen Gewichten, später getrennte CUDA-native Lernsemantik und physische Paritäts-/Funktionsprüfung.
6. **Integration:** Modalitäten, reale/synthetische Schnittstellen, Handlung, kontrollierte sensorisch-motorische Kreise, Gedächtnis und Replay; kausale Nutzung von Information und schließlich generalisierende Weltmodelle.
7. **Höhere/übergreifende Forschung:** Selbstmodell, technische Identität, Denken, Meta-Kognition, Safety und Welfare sowie die epistemischen und philosophischen Ziele. Grundlegende Schutzmaßnahmen und Integrität sind bereits ab Beginn verbindlich; nur die funktional anspruchsvolleren Versuche hängen von Vorstufen ab.

Innerhalb der Arbeitsfolge soll jeweils eine kanonische Frage mit ihren zugeordneten Hypothesen und gültigen Protokollen geprüft werden. Keine automatische Interpretation und keine EVID-Promotion. Falls eine Frage noch keinen ausführbaren, angemessenen Versuchsplan besitzt, ist die nächste Arbeit für diese Frage die Herstellung des fehlenden Vertrags oder die ausdrückliche Dokumentation eines Blockers. Im Fahrplan werden alle Fragen weitergeführt; eine Blockade ist keine Löschung.

### 11.3 Zusatzstrang: Vom neuronalen Funktionsgatter zur Hardwarefunktion

Der neue Gatterstrang ist absichtlich klein. Der vorgesehene Test nutzt eine rein neuronale Ausgabe und einen festen Reset-/Auslesevertrag. UND und ODER sind lernbare, linear separierbare Beziehungen; sie eignen sich als erste überschaubare Zielaufgaben. XOR folgt als getrennte, nichtlinear separierbare Aufgabe und darf nicht als automatisch bestanden gelten. Temporär kodierte XOR-Klassifikation wurde bereits in früheren SNN-Arbeiten untersucht [P4]. Der Forschungswert für MHRN liegt daher in der eigenen reproduzierbaren kausalen Implementierung und im Vergleich der vereinbarten Kontrollen.

| $x_1$ | $x_2$ | UND | ODER | XOR (spätere Studie) |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 |

![Zwei Eingangskanäle speisen ein neuronales Netz; die trainierbaren synaptischen Zustände bestimmen seine Ausgabe. Eine feste Auslese misst die Ausgangspopulation. Ziel und Reward sind ausschließlich im Training verbunden und im Test abgetrennt.](figures/07-gate.svg)

*Abbildung 7. Vorgeschlagener Gatterversuch; keine Beobachtung oder existierende MHRN-Lernleistung. Verdeckte abschließende Testdaten sind nicht der Lernfunktion zugänglich.*

Zwei vollständige Lern- und Prüfphasen sind notwendig: Während des Trainings kann eine vorher deklarierte Regel unter Verwendung der Zielgröße verändert werden. Während des Tests bleibt der gelernte Zustand eingefroren und der Zielkanal wird vollständig abgetrennt. Der Test führt alle vier Eingabekombinationen auf neuen Sequenzen und Zeitverschiebungen aus, damit der Erfolg nicht lediglich auf der Reihenfolge oder Kodierung der Trainingsbeispiele beruht. Eine handkodierte Referenz prüft den Daten-/Auslesevertrag, stellt aber niemals die neuronale Leistung dar. Der [vollständige separate Protokollvorschlag](GATE_PROTOCOL_PROPOSAL.md) enthält Kontrollarme, Seeds, Lern-/Testtrennung und quantitative Erfolgskriterien. Vorab festzulegen sind die tatsächlichen Lern- und Zustandsverträge.

### 11.4 Weiterführende Fragen, offene Grenzen und Abschlusskriterien

Die ursprünglichen Stages 7–10, umfangreichere Biophysik, Theoriefragen, reale weitere Sensorik, Safety und Meta-Forschung bleiben langfristige Ziele. Der Reihenfolge dieses Programms liegt keine Annahme zugrunde, dass alle früheren hypothesengebundenen Untersuchungsergebnisse positiv sein müssen. Negative Befunde, angemessen eingegrenzte Nullbefunde und gültig dokumentierte Blockaden können die nächsten Schritte bestimmen. Jeder Wechsel der Hypothese muss als neuer Schritt erkennbar sein. Vollständigkeit des Forschungsbestands ist ein prüfbarer Anspruch an Quellen und Daten, nicht das Recht, fehlende Einträge durch Plausibilität zu ersetzen.

Vor Erhebung einer neuen kanonischen Versuchsserie sind gültige Protokollversion, Seedstrategie, Kontrollarme, Datenverfügbarkeit, Ressourcenbudget, CI-/Release-Stand, Freeze, menschliche Ausführungsbefugnis und Regeln der Evidenzprüfung zu prüfen. Die Kandidatenfassung bleibt bis zur fachlichen und redaktionellen Abnahme getrennt von der aktiven Publikation. Die vollständige ursprüngliche Landschaft, einschließlich Stage-6-Kompression, struktureller Plastizität, digitalen Sinnen, Safety, unabhängiger Replikation und aller historisch dokumentierten Entscheidungen, bleibt im Detailband und dessen Registern erhalten.

**Quellen und Vertiefung:** [Teil XI](../2026-09-17_recursive-epistemics_v1.8/parts/11_open_landscape.md), [5D-R2-Präregistrierung](../../preregistrations/PREREG-5D-MATCHED-R2.md), [Forschungsrichtungsregister](../../registry/directions.yaml), [vollständiger Forschungsfahrplan](RESEARCH_ROADMAP.md).

## Quellen- und Nachweisapparat

Dieser Nachweisapparat ist auf die in der neuen Lesefassung direkt verwendeten Quellen beschränkt. Der vollständige vorhandene Literaturapparat, Quellenindex, Inhaltsintegration, Vorarbeiten und Register bleiben in Edition 1.8 erhalten. Für [P1–P4] wurden die vorhandenen bibliografischen Angaben und öffentlich zugänglichen Originalabstracts abgeglichen (Autorenseite, Science, PubMed und CWI). Die Aussagen beschränken sich auf den jeweiligen belegten Modell- oder Mechanismusscope. Dies ist keine neue Volltext-/Literaturprüfung des gesamten Buchs. Vor einer Publikation ist die vollständige Zitationsprüfung anhand des Zieljournals durchzuführen.

### Primärliteratur

- **[P1]** Izhikevich, E. M. (2003). Simple model of spiking neurons. *IEEE Transactions on Neural Networks, 14*(6), 1569–1572. [DOI](https://doi.org/10.1109/TNN.2003.820440), [Original des Autors](https://www.izhikevich.org/publications/spikes.pdf). Modellfamilie, kein MHRN-Funktionsnachweis.
- **[P2]** Markram, H., Lübke, J., Frotscher, M., & Sakmann, B. (1997). Regulation of synaptic efficacy by coincidence of postsynaptic APs and EPSPs. *Science, 275*(5297), 213–215. [DOI](https://doi.org/10.1126/science.275.5297.213). Experimenteller synaptischer Zeitbezug.
- **[P3]** Bi, G.-Q., & Poo, M.-M. (1998). Synaptic modifications in cultured hippocampal neurons: Dependence on spike timing, synaptic strength, and postsynaptic cell type. *Journal of Neuroscience, 18*(24), 10464–10472. [DOI](https://doi.org/10.1523/JNEUROSCI.18-24-10464.1998), [Originalabstract](https://pubmed.ncbi.nlm.nih.gov/9852584/). Biologischer STDP-Präzedenzfall, kein Gleichheitsclaim eigener Regel.
- **[P4]** Bohte, S. M., La Poutré, J. A., & Kok, J. N. (2000). *Error-backpropagation in temporally encoded networks of spiking neurons*. CWI, Software Engineering [SEN] (technischer Bericht). [Originalnachweis und Volltext](https://ir.cwi.nl/pub/4369). Der Abstract berichtet SpikeProp und temporal kodierte XOR-Versuche. Daraus wird allein der etablierte Forschungspräzedenzfall abgeleitet; keine Behauptung, MHRN verwende denselben Algorithmus oder erreiche die dortige Leistung.

### Projektprimärartefakte

- **[M1]** [EVID-2026-18](../../registry/evidence/EVID-2026-18.json), registrierte Einzelzell-Konformität mit Review und Geltungsgrenze.
- **[M2]** [EVID-2026-19](../../registry/evidence/EVID-2026-19.json), registrierte begrenzte Topologie-/Propagationsstudie.
- **[M3]** [EVID-2026-20](../../registry/evidence/EVID-2026-20.json), registrierter enger Zeitordnungsclaim.
- **[M4]** [Gateway-R1-Präregistrierung](../../preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json), [Freeze-Status](../../preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json), [Runner](../../../src/research/experiment_suite.py), [historischer Grenzaudit](../../experiments/EXP-EMP-20260913-A3/026-gateway_learning_boundary_v1/manifest.json).
- **[M5]** [Gateway-Forschungsprogramm](../../preregistrations/gateway_rq_programme_r1.json), [Freeze-Status](../../preregistrations/gateway_rq_programme_r1.freeze.json), ursprüngliche [RQ](../../registry/questions.gateway.yaml) und [H](../../registry/hypotheses.gateway.yaml).
- **[M6]** CL-003 [Results](../../experiments/EXP-S6-SEM-CL-003/results/results.json), [Human Review](../../experiments/EXP-S6-SEM-CL-003/results/results.json.review.json); DATA-only.
- **[M7]** [Hardware Acceptance 29.12.2026](../../../docs/canonical/HARDWARE_ACCEPTANCE_2026-12-29.json), begrenzter technischer Bericht mit seinen expliziten Ausschlüssen.
- **[M8]** [Kanonischer CUDA-Backend-Vertrag](../../../docs/canonical/CUDA_BACKEND.md), Parität D1/D2, Lernvertrag und weitere Grenzen.

### Vollständige historische Dokumentation

- [Aktive Edition 1.8](../2026-09-17_recursive-epistemics_v1.8/README.md) mit 11 ursprünglichen Teilen, [vollständigem Manuskript](../2026-09-17_recursive-epistemics_v1.8/MANUSCRIPT.md), [Referenzen](../2026-09-17_recursive-epistemics_v1.8/REFERENCES.md), [Forschungsregister](../2026-09-17_recursive-epistemics_v1.8/RESEARCH_REGISTER.md), [Quellenindex](../2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md), [Corpus-Integration](../2026-09-17_recursive-epistemics_v1.8/CONTENT_INTEGRATION.md) und [Manifest](../2026-09-17_recursive-epistemics_v1.8/manifest.json).
- [Frozen 1.5](../FROZEN_V1.5.md) und [Vorgänger 1.7](../2026-09-15_recursive-epistemics_v1.7/README.md).
- [Abschnittsnachweis](SECTION_CROSSWALK.md), [Forschungsfahrplan](RESEARCH_ROADMAP.md), [vollständiger Registerexport](GOAL_INVENTORY.json), [zusätzlicher Gatter-Protokollvorschlag](GATE_PROTOCOL_PROPOSAL.md), [Revisionsbericht](REVIEW.md).
