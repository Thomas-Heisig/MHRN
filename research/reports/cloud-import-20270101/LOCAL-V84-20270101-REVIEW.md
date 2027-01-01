# V84 – Lokale CPU-Replikation der Musterüberlappung, 1. Januar 2027

Thomas-PC, WSL2 Ubuntu, Python 3.12.3, isolierter CPU-Kern, unveränderter Alpha.9-Quellstand `cd2f242636b85256c2de35467c7a684fa70f7309`, abweichende Laufzeitumgebung vom Cloud-Original. Technischer Vorlauf: 3 Arme, 7.344 native Schritte, archiviertes Review exakt. Hauptlauf: 12 Seeds × 3 Überlappungen, 36 Arme, 88.128 native Schritte, 10.368 Trainingsepisoden, 4.320 Probeepisoden. Beide Supervisoren exit 0, Quellprüfsummen vor/nach Lauf bestätigt, keine verbleibenden Prozesse, RAM-Grenzwerte eingehalten.

| Überlappung | Vollmuster korrekt | Unbekannte Teilmuster korrekt | Mehrfachantworten |
|---|---:|---:|---:|
| 0 % | 48/48 | 240/240 | 0 |
| 25 % | 48/48 | 240/240 | 0 |
| 50 % | 0/48 | 0/240 | 288 |

Primär 25 %: alle 12 Seeds und 5 vorab festgelegten Kontrollvergleiche bestanden (Holm-p = 0,00244140625). Die fälschlich verstärkten eindeutigen Verbindungen nehmen bei 50 % Überlappung im Mittel von 0,05 auf 0,494823 zu. Alle 41 Rohdateien inkl. Fixture und Abschlussdateien bytegenau identisch zum Cloud-Original; unverändertes Review ergibt exakt dieselben Ergebnisse.

**Einordnung:** Reproduziertes natives beaufsichtigtes assoziatives Lernen mit begrenzter Toleranz gegenüber Überlappung, keine autonome Boolesche Funktion, keine neuen Klassen, kein unabhängiges menschliches Review/EVID. Die Fehlermuster bei 50 % sind ein reproduzierter Hinweis auf Übersprechen, nicht der Nachweis einer allgemeinen Grenze. Lokale Rohdaten inkl. Supervisorbelege unter `artifacts/local-replications-20270101/v84/`. Kein weiterer offizieller Katalog-ID; 90/110 weiterhin gültig lokal.
