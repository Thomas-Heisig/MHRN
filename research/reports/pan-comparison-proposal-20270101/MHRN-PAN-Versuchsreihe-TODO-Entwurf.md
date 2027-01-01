# TODO-Vorschlag: MHRN-Versuchsreihe und Modell-/Feedbackvergleich

Stand 1. Januar 2027 — privat, prospektiv, nicht in Repository/Experimentregistry übernommen. Kein Lauf freigegeben.

## P0 — Vorbedingungen, Semantik und Nachvollziehbarkeit
- [ ] 12.096-Zellen-Matrix fachlich und auf exakten Research-Quellstand prüfen; alle nicht implementierten und aliasgleichen Fälle sichtbar lassen.
- [ ] Native Izhikevich-/LIF-Verträge und Playground-Profile getrennt führen; RS/Sensory/Motor als parameteridentische Rollen; FS-Label nicht mit kanonischer inhibitorischer Synapse verwechseln.
- [ ] Core-Lernfunktionen STDP, Eligibility und Reward mit ausgeschaltetem Lernen, Sham und nativer teacher-/reward-freier Probe; native AND/OR/XOR, Assoziation, Überlappung als separate präregistrierte Aufgaben planen.
- [ ] PAN-Off-Adapter für gleiche PAN-AdEx-Membranparameter/Bias, PAN-Zustands-Off/zero-Feedback/closed-live/yoked replay klar trennen; Dosis und zeitlicher Verlauf des Feedbacks messen.
- [ ] Exakte Yoked-Replay-Aufzeichnung/Wiedergabe pro Tick/Neuron mit Input-/Spender-/Empfänger-Hash, zusätzlicher externer Aktions-/Reward-Kontrollpfad, kein Ziel-/Policy-Leak.
- [ ] CPU-PAN-Semantik (RQ-PAN-SEM-001) einfrieren, D2/D3c-Verträge und physische RTX3060-FE3-Quittung fachlich prüfen; keine automatische Wave5B-Freigabe.
- [ ] CUDA-Membran-Hybrid, CUDA-PAN-Hybrid und kanonischen CUDA-Replay getrennt bezeichnen; GPU-Plastizität Alignment-Draft schließen, vollständige Reward-/Trace-/State-/Restore-Parität und Grenzfälle.
- [ ] Nicht implementierte CUDA-Neuronenprofile nur nach validierter Portierung integrieren; keine stille CPU-Substitution.
- [ ] Festes Seed-/Input-/Topology-/Config-/Source-Schema, Kollisionsaudit gegen lokale Archivdaten, Ressourcen-/Idle-/Gate-Receipts, exklusive neue Run-IDs. Keine Wiederholung ohne neue dokumentierte Freigabe.
## P1 — Vollständige planbare Experimentblöcke
- [ ] A0: 14 Playground und 9 native Profil-Labels, 4 Stimuli und 6 Seeds, bedingte 3 GPU-Membranprofile; numerische Konformität, tatsächliche Spike-/Reset-/Zeitordnung; Modelle/Parameter nach Quelle ausweisen.
- [ ] A1: 9 Core-Profile × 4 Lernbedingungen × 2 Homeostasebedingungen × 12 Seeds je Lern-Task, echte native Gewichtsänderungen und Ausgabe; Reizschwellen/Spontanaktivität gesondert untersuchen.
- [ ] B0: 2.952 CPU-Zellen × 2 Screening-Seeds, 64 Neuronen/256 Kanten/512 Ticks; tatsächliche Funktionsaktivierung und Alias-Kontrollen.
- [ ] B1: alle nach Semantikprüfung freigegebenen CPU-Zellen × gemeinsame 12 Seeds; negative, stille, mehrfache und falsche Ausgaben erhalten.
- [ ] C: 720 bedingt mögliche GPU-Zellen mit gleichen CPU-Partnern erst nach Parität; 2 Screening-Seeds, dann 12 gepaarte Seeds; CPU-/VRAM-/Host-RSS-/Laufzeit-Messung mit tatsächlichen Komponenten.
- [ ] E: 1.296 Yoked- und 216 PAN-Off-Zellen nach geprüften Adaptern hinzufügen; restliche 6.912 nicht unterstützte Backendfälle ausdrücklich blockiert erhalten und Portierung separat planen.
- [ ] Topologie, PAN-Feedbackparameter, Growth/Health/Apoptose, EVENT_ONLY/TICK_ONLY/HYBRID und gemischte Neuronen in getrennten matched Blöcken erweitern; explizite Extrem-/Null-/Perturbationsversuche.
## P2 — Realdaten und externe Vergleichsbasis
- [ ] UCI-HAR-Rohdaten, SHD, DANDI 001351/000021: Lizenz/Version/Asset-SHA und exakte Probanden-/Session-Splits prüfen, keine Datenleckage, keine persönlichen Identitätsdaten.
- [ ] Physikalisch dokumentierte Encoder/Decoder und Datenadapter; Realdaten-Holdout ohne Reward/Lehrer/Policy-Bias und getrennt von technischen Fixture-Läufen.
- [ ] D0: feste kleine reale Trainings-/Validation-/Holdout-Kohorten auf allen kompatiblen Konfigurationen mit 2 Seeds; echte native Funktion oder negativer Befund, keine automatische Klassifizierung über externes Modell als Ersatz.
- [ ] D1: nach Pilot und Freigabe vollständige gepaarte Datensatz-Reihe mit 12 neuen Seeds je kompatibler Zelle; später volle Datenkollektion, starke externe Referenzen.
- [ ] Patch-clamp f-I-/Rheobase-/ISI-/Spannung-/Spike-Modelle an Trainingstieren kalibrieren, unabhängige Holdout-Tiere; Neuropixels nur begrenzte Teilmenge, keine biologische Kausalitätsbehauptung.
- [ ] Referenzbenchmarks (Brian2/gerecht vergleichbares SNN, einfache RB-/Logistik-/Mehrheits-/Random-Baseline), gleiche Input-/Output-/Trainingsbudgets. Keine „besser“ ohne gemessenen Effekt.
## P3 — Darstellung, Review und Veröffentlichung
- [ ] Katalog: nominale Matrixgröße, technisch wählbar, Adapter fehlt, nicht unterstützt, ausgeführt/ungelaufen, valide negativ/positiv, Review offen, unabhängige Replikation — getrennt zählen.
- [ ] Pro Modell/Mechanismus/Feedback/Backend: gemessene Vor-/Nachteile, Rohdaten-/Manifestlinks, Scope, Ressourcendaten, Fehlerfälle und fachliches Review; filterbarer Vergleich im Experimentlabor, keine Vermischung mit Live-Playground.
- [ ] Geplante Hypothesenfamilien und Mehrfachvergleich, Konfidenz-/Effektgrößen, heldout Bestätigung; Review jeder Versuchsgruppe unabhängig von Ergebnisrichtung, keine automatische EVID-Promotion.
- [ ] Erst reviewed, reproduzierbare sauber abgegrenzte positive/negative Befunde und Daten-/Lizenzfreigabe in Research/Manuskript. Externe wissenschaftliche Replikation gesondert.
