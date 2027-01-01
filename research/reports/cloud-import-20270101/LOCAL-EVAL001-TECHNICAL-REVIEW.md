# Lokale technische Nachprüfung RQ-EVAL-001

130/130 Rohdatenarme, 33.280 native Zeitschritte gemäß gespeichert kontrollierter Trace; 10 feste Seeds. SHA-256, Graph-/Antwortdigest, Kantenbudget, Spikezahlen und alle Seeds/Bedingungen unabhängig nachgerechnet. Manifest completed/valid, Source/Runtime MATCH; im lokalen Git-Stand dirty, keine EVID-Freigabe.

| Bedingung | Mittlere Ausgabespikes |
|---|---:|
| geometry_2d | 71.70 |
| geometry_3d | 80.00 |
| geometry_4d | 74.80 |
| geometry_5d | 77.00 |
| geometry_6d | 76.20 |
| geometry_8d | 74.20 |
| fixed_graph_label_2d | 77.00 |
| fixed_graph_label_3d | 77.00 |
| fixed_graph_label_4d | 77.00 |
| fixed_graph_label_5d | 77.00 |
| fixed_graph_label_6d | 77.00 |
| fixed_graph_label_8d | 77.00 |
| random_graph | 69.60 |

| 5D minus | Differenz | 95% Bootstrap-KI | Holm-p |
|---|---:|---|---:|
| 5D-2D | 5.30 | [-2.1, 12.2] | 1.000000 |
| 5D-3D | -3.00 | [-9, 4.5] | 1.000000 |
| 5D-4D | 2.20 | [-3, 7.7] | 1.000000 |
| 5D-6D | 0.80 | [-4.4, 5.8] | 1.000000 |
| 5D-8D | 2.80 | [-3.4, 9.7] | 1.000000 |

Bei identischen Kanten stimmen 50/50 gepaarte vollständige Spike-Traces über die unterschiedlichen Labels überein. Kein Beleg für einen allgemeinen 5D-Vorteil; Geometrie beeinflusst Kanten, Eingangsgrad und Motive nicht vollständig kontrolliert. Explorative Auswertung, keine unabhängige menschliche Review, keine Lernleistung.
