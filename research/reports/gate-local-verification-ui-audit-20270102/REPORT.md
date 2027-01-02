# MHRN – technische Abnahme und Ziel 10/10 (02.01.2027)

**Status: in Arbeit, kein Release, keine wissenschaftliche Evidenz.**

Ausgangsaudit: 77/77 sichtbare Routen, 15 priorisierte Befunde. Die Bewertung ist eine Nutzersicht; technischer Test, wissenschaftlicher Beleg und unabhängige Replikation bleiben getrennt. Das Ziel 10/10 verlangt insbesondere, dass alle vorgesehenen Benutzerabläufe tatsächlich auf dem lokalen Research-System funktionieren, Status und Messwerte stimmen, keine doppelten Datenquellen existieren und sichere Konfigurationsgrenzen klar erkennbar sind. Funktionierende Alt-Funktionen und ursprüngliche Forschungsdaten bleiben erhalten. Nicht ausgeführte, nicht autorisierte oder nicht implementierte Funktionen werden nicht als bestanden bewertet.

## Tatsächlich beobachtete Entwicklung

- 3.055/0/75 lokaler Volltest des ersten integrierten Standes. Danach im sichtbaren isolierten Test erkannt: YAML-Loader verlor Experience-Konfiguration; diese wurde vollständig und opt-in erhalten. Zweite Ursache: Post-Tick-Hook bekam nächste Grenze statt abgeschlossenem Tick, dadurch kein Gedächtnis. Korrektur: 34 fokussierte Tests, später 3.061/0/75 vollständige Tests. Kein Eingriff in produktive Hostsensoren.
- Fünf echte CPU-Zyklen im isolierten Test, 16 Neuronen, 48 Synapsen; deterministischer, simuliert gekennzeichneter Sensordatenstrom, fünf gemessene Gedächtnisdatensätze bei Tick 0–4, keine Spikes/Aktionen/Vorhersagen. Technischer Test, keine DATA/EVID, kein autonomes Lernen. Frühere Fehlversuche bleiben erhalten.
- Pipeline-Anzeigen nutzen jetzt tatsächliche Beobachtungen getrennt von bloßer Konfigurationsabsicht; Einträge Sensor/Encoder/SNN/Decoder tatsächlich beobachtet, Aktor/Feedback nicht beobachtet. 37 gezielte Tests; der offizielle Quellnachweis 4e69ea1d: 3.062 bestanden, 0 Fehler, 75 bedingte Skips, Quellbaum unverändert.
- Auf Thomas-PC realer RTX 3060 Hardware-Smoke, 64 Neuronen, Blockgröße 64, CPU-Gate-Referenz und zwei CUDA-Ausführungen: D2-Abweichung 0, exakt identische GPU-Wiederholung, hardware receipt `f4fd8cfe932b421ebe60c5814928b984`, SHA `48e758bf068ff4415c809ecd37289ab30a3835dd855cfcaa244e732732d113b8`. Engineering Verification, nicht kanonische CUDA-Lernsemantik. Browser zeigte infolge eines DOM-Wrappers gleichzeitig PENDING und Bestanden; reproduzierter und mit Browserregression bestandener Fix (Status-Verknüpfung am gemeinsamen Artikel statt unmittelbarem Elternknoten, automatische Historie-Aktualisierung).
- Research-Schutz: altes Journal bytegenau bestätigt, frühere B5D-Datei gesichert. Gestopptes Originalnetz 10.000 Neuronen, 96.001 Synapsen an Controller-Grenze Tick 450 per Snapshot gespeichert und Header-/Invariantentest bestanden. Hash des neuen Snapshots `7847DB1CA89ACA6247C6FED879E5FDBC3BA6EBF737C5010BC70AD115446E20EF`. Kein Neulauf des Originalnetzes.

## 15 Auditpunkte – Abnahme nach Aktualisierung

| ID | Ziel | Nachweis bisher | Noch zu verifizieren |
|---|---|---|---|
| UI-01 | Konsistente Runtime/Quell-Gates | gemeinsamer Runtime-Beleg, Tests | live Research-Stopp/Ansichten, Tickindex vs. Controllergrenze klar |
| UI-02 | Struktur/Heatmap | gemessene Journalquelle, Abdeckung, Regression | aktiver Research-Snapshot/echter leerer Zustand |
| UI-03 | Reife/Release | getrennte Engineering/EVID/extern, datiert | Live-Abgleich Katalog und Release |
| UI-04 | Snapshot-Metadaten | tatsächliche B5D-Header; Tick 450 bestätigt | Live-Historie, Auswahl und Darstellung |
| UI-05 | Körper/Sensorik | fünf isolierte Zyklen, klare Konfigurationsabsicht | reale Aktionen/Feedback getrennt; aktives Research-Profil absichtlich deaktiviert |
| UI-06 | Kognition | fünf reale simulierte Memory-Einträge | Live-Gedächtnis-/Vorhersagegrenzen, kein autonomer Anspruch |
| UI-07 | Werkstatt | Zusammenfassungen, Einheiten, rohe Details optional | Replay/Export und klare Bedienung live |
| UI-08 | Lesbarkeit | Kontrast, Testviewport 390, A+ | Live-Zoom 100/125/150 %, Tastaturfokus |
| UI-09 | Netzwerkanalyse | tatsächliche Methode, Sample/Tick, Regression | Live-Viewer/Jobauswahl und Quellen |
| UI-10 | Research-Chat | lokale quellengebundene Antwort, Web opt-in | reale lokale Modellverfügbarkeit und Nutzerführung |
| UI-11 | Releases | aktuelle Quellen, getrennte historische Liste | lokale Anzeige mit echten Freigaben |
| UI-12 | Redundanz | gemeinsame Status-/Review-/Forschungsquelle, 77 Routen erhalten | alle Routen erneut und gemeinsame Komponenten erst nach Abnahme vollständig beurteilen |
| UI-13 | Reader | Kapitel/Index/Rückweg, Tests | echte Artikel, einfache Sprache, Navigation |
| UI-14 | Einsteiger | echte Replay-Auswahl, Fokus/Scroll | Tastaturweg und schmaler Viewport, echte Daten |
| UI-15 | CUDA | 64-Zell-Hardware-Smoke erfolgreich; genaue gespeicherte technische Belege | korrekter sichtbarer Badge, spätere breitere native CUDA-Äquivalenz bleibt separat |

## Branch-Grenzen

Main: geprüfter Code, keine neuen Owner-Rohdaten. Develop: gleicher Code, eigene Historie/Forschungsstände. Research: Originalmessungen, Reviews und lokale Arbeit erhalten. Clean: reproduzierbares datenfreies Installationspaket. Historische oder präregistrierte eingefrorene Branches nicht willkürlich umschreiben. Erst frische source-bound Gates, dann Aktualisierung. Hosted CI bleibt ein eigener echter Prüfschritt, keine künstliche Freigabe. Wissenschaftliche Reife getrennt bewerten.

## Abschließende technische Quellprüfung

Research-Quellstand eda03097828468b0625fa89a4d4b9215751df3d2, Digest 4b39f6825563393a6f0e0d66367f7d4c3efddbc4c0256b273306a7dc7c0e929e. 3.062 bestanden, null Fehler, 75 bedingte Skips, Quellbaum unverändert; lokales A 22/22 (110/110 erforderliche Testknoten), B 24/24, C 17/17. Kanonisches A 8/22 wegen fehlendem unabhängigen Hosted-CI-Beleg; externes CI unknown, Release nicht freigegeben. Black/Ruff/Mypy 431 Dateien/Pyright 0. Die vier statischen Typfehler und der Windows-Konsolencodierungsfehler wurden unverfälscht aufbewahrt. Alle sieben sekundären Prüfungen bestanden. Der CUDA-JSON-Beleg ist die über die geschützte lokale API verifizierte JSON-Projektion, nicht als byteidentische Dateikopie bezeichnet. Live-Abnahme und tatsächliche aktiven Branch-Aktualisierungen noch ausstehend.
