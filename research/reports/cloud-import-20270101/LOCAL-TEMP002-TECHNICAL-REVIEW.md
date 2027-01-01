# Technische Nachprüfung RQ-TEMP-002 (lokal, 01.01.2027)

EXP-LOCAL-TEMP002-20270101 wurde im lokalen Browser ausgeführt. Manifest completed/valid, kein Laufzeitfehler, Quell-/Laufzeitbytecode MATCH. 60/60 Rohdatensätze (20 Seeds × 3 Bedingungen) wurden gegen SHA-256, Größe, Zustand des Run-Index, Seed und Bedingung geprüft. Ticks 32 je Arm, 1920 insgesamt. 

| Bedingung | n | Ausgabespikes | Gesamtspikes |
|---|---:|---:|---:|
| forward | 20 | 2 | 6 |
| reverse | 20 | 2 | 6 |
| simultaneous | 20 | 1 | 3 |

Vorwärts/Rückwärts haben für alle 20 gepaarten Seeds jeweils exakt denselben Sequenzdigest und dieselben Spikezahlen. Unterschiede gegenüber gleichzeitiger Anregung belegen in diesem kleinen Versuchsmodell lediglich eine Reaktion auf zeitlichen Abstand, keine Unterscheidung der Richtung/Reihenfolge. Kein registrierter Inferenztest, keine statistische Signifikanzbehauptung. 

**Bewertung:** technische lokale Reproduktion erfolgreich; spezifischer Nachweis vorwärts vs. rückwärts nicht erbracht. Die Quelle meldet dirty working tree (bestehende unversionierte Forschungsverzeichnisse); EVID blockiert, menschliche Review nicht durchgeführt. Keine Statusänderung an Manifest oder Registry. Bereits gemessene RQ nicht als neuer RQ-Fortschritt zählen.
