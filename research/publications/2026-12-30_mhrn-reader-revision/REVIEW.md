# Redaktionelle Review- und Integritätsakte

**Arbeitsrevision vom 30. Dezember 2026; nicht wissenschaftlich angenommen, nicht extern peer-reviewed, keine DOI, keine DATA/EVID oder Experimentfreigabe.** Alle fachlichen Korrekturen bleiben Gegenstand menschlicher Review. Referenzbasis: öffentliches Develop `a72c38c984a7e1309599dddaa81b0df82d048b3b`. Die veröffentlichte Alpha.9-Software und die offizielle 1.8-WIP-Publikation sind unterschiedliche Objekte.

[Leseführung](README.md) · [Manuskript](MANUSCRIPT.md) · [Originalquellen](../2026-09-17_recursive-epistemics_v1.8/SOURCE_INDEX.md) · [Prospektive Forschungsergänzung](PROSPEKTIVE_AKTIVITAET.md)

## Gegenstand und Vollständigkeitsgrenze

- Neue zusammenhängende Lesefassung aller elf Teile mit klaren Fragestellungen, Überschriften, Erklärungen, Übergängen, differenzierten Untersuchungs-/Methodenbeschreibungen, Ergebnissen und Begrenzungen, philosophischer und methodischer Diskussion sowie zweitem Forschungsschwerpunkt Rekursive Epistemik.
- 340 historische Überschriften werden in einem einzigen Linknachweis vollständig erfasst. Der alte Detailband vom 29. Dezember (alle Originalabschnitte, längere Originalargumentation und Quellen) bleibt unverändert zugänglich. Die neue ca. 10.000 Wörter umfassende Lesefassung ersetzt nicht wortgleich die über 36.000 Wörter des originalen 1.8-Manuskripts und behauptet keine vollständige Einzel-Redline aller historischen Sätze. Die Gesamtdarstellung besteht aus beiden Leseebenen und dem Quellenapparat.
- Originale Forschungsfragen, Hypothesen und Claims im vollständigen Themenregister: 127 reguläre + neun philosophische RQs, 155 H, 19 Claims, 310 eindeutige IDs in ihren unveränderten Originalregisterdateien; dazu 93 ursprüngliche reguläre Domains und sieben separat dargestellte Syntheseclaims. Der Originalwortlaut wird hinsichtlich Whitespace und Markdown-Zeichen, nicht inhaltlich normalisiert. Das originale Rohregister bleibt maßgeblich; der frühere vollständige maschinenlesbare Export bleibt erhalten.
- Vergleichende Prüfung von 25 Registry-/Eingangsdateien, 45 historischen Editionsdateien und 24 Outputs der vorherigen Revision anhand ihrer dokumentierten SHA-256-Werte: 94/94 passend. Die Revisionsakte nutzt diese tatsächlichen Originalquellen, nicht eine neue, abweichende RQ-Zuordnung.
- Elf kanonisch vorgesehene Richtungen bleiben ausdrücklich `awaiting_canonical_source`, leere Liste/Zuordnungen. Die Lesepfade und Kapitel sind redaktionell, nicht als Ersatz dieser Richtungen ausgegeben.
- Vierzehn neue prospektive Aktivitätsfragen mit gesonderter Leitfrage, Kontrollen, Grenzen und überprüften biologischen Primärquellen; zusätzliche Details zu individuellen Schwellen, regulierter endogener Aktivität, getrenntem begrenztem Zell- und Synapsenwachstum sowie späteren Eingabekanälen sind ein Vorschlag. Die bereits festgelegte vollständige Baseline-Wiederholung und ihr Review gehen vor. Keine neue Modell-/Versuchsausführung, neue Registry-ID, vorweggenommene Präregistrierung oder veränderte Primärquelle. Ergänzt wurden ein vollständiger prospektiver P0–P4-Versuchsvertrag, eigenständige zukünftige Funktions-/CUDA-/Benchmarkprotokolle und ein datierter begrenzter Zwischenvermerk der getrennten tatsächlichen Engineering-Kampagne. Die reine Redaktions-/Dokumentationsrevision ist strikt von deren tatsächlichen Läufen getrennt.

## Prüfungen der Redaktion

Das deterministische Skript [build_reader_index.py](build_reader_index.py) erzeugt oder prüft ausschließlich die beiden lokalen redaktionellen Indizes. Originalquellen werden vor der Erzeugung gegen die vorherige dokumentierte Prüfsumme geprüft. Bei Abweichung bricht das Skript ab; eine Quellenstandsänderung erfordert eine neue ausdrücklich dokumentierte Revision. Aus dem Repository-Wurzelverzeichnis:

```bash
python research/publications/2026-12-30_mhrn-reader-revision/build_reader_index.py --check
python scripts/check_doc_consistency.py
python scripts/audit_document_governance.py --strict-review
python scripts/check_scientific_maturity_integrity.py
python scripts/build_publication_edition.py --check
```

Für die tatsächliche Review bleibt entscheidend, ob jede ergänzte Aussage ihre konkrete Primärquelle trägt. Die biologische Literaturergänzung ist quellengebundene Motivation (über Originalveröffentlichungen bzw. tatsächliche Autorenabstracts), keine systematische externe Validierung. Die übrige Literatur und die aufgenommenen Befunde werden aus den vorhandenen Originalartefakten der eigenen Arbeit abgeleitet. Dabei gilt besonders: EVID-17 retired, Stage-6 CL-003 akzeptierte Interpretation und dennoch DATA-only, allgemeine 5D-Überlegenheit offen, CPU-Lehrdemonstration keine autonome Funktion, CUDA-Alignment offen. Keine rückwirkende Änderung von Quellen, Reviews und historisch negativen Ergebnissen.

## Tatsächlich ausgeführte redaktionelle QA (30.12.2026)

- `build_reader_index.py --check`: alle 94 historischen Pin-Prüfsummen korrekt, 310 eindeutige Registry-IDs, 136 RQs, 155 H, 19 Claims, sieben Syntheseclaims, alle 340 Originalüberschriften; 1.122 lokale Leserlinks und 452 Markdown-Abschnittsanker ohne Fehler. Lokale Links wurden statisch am tatsächlichen Dateisystem und den Überschriften/Anker-IDs geprüft; kein öffentlicher Server wurde verändert.
- `check_doc_consistency.py`, `check_scientific_maturity_integrity.py`, `check_meta_research_system.py`: PASS. Offizielle Dokumentgovernance mit `--strict-review`: PASS. Die offizielle Katalogprüfung meldet `clean` unter dem bestehenden, ausdrücklich definierten Allowlist-Vertrag; keine neue Ausnahme ergänzt. Die bisherigen Registry-Generatoren ergaben keinen inhaltlichen Drift.
- Offizieller unveränderter 1.8-Builder `--check`: PASS, 21 generierte Originalausgaben, 9.412 gepinnte Git-Quellobjekte und 411 historische Publikationsdateien; keine Neuschreibung. Die unvollständige Partial-Clone-Umgebung wurde durch einmaliges Nachladen exakt fehlender öffentlicher Original-Git-Blobs vollständig gemacht, nicht durch eine gelockerte Prüfung.
- 27 vorhandene Publikations-/Governance-Regressionstests (`test_publication_v18_audit_metadata.py`, `test_publication_v17_document_governance.py`, `test_publication_edition.py`) bestanden. Redaktionelles Generator-Skript zusätzlich Black/Ruff geprüft. Die neue Leselandkarte wurde tatsächlich als 1.000 × 500 Pixel über librsvg/Cairo gerendert und visuell ohne Textüberlappung kontrolliert. Kein MHRN-Lauf, kein neuer wissenschaftlicher Versuch und kein Gerätezugriff wurde für diese Redaktion ausgeführt. Die gehostete CI für diese neue Revision bleibt separat zu prüfen.

## V38-Nachtrag: überprüfte Archivkampagne und Aussagegrenzen

Die drei übergebenen vollständigen Originaldokumente V38, exklusive 419-Dispositionsmappe und 115-Fälle-Messledger wurden privat byteweise gegen die übergebenen SHA-256-Werte geprüft (3/3 exakt). Eine unabhängige redaktionelle Kreuzprüfung bestätigte 419 eindeutige Archiv-IDs in 421 Manifestpfaden, 115 exakt gleiche vollständige IDs in Disposition und Ledger, 5.808 widerspruchsfreie zugeordnete Rohzeilen, 43 verschiedene reguläre RQ-Bindungen und 114 gemessene Release-Alpha.9-Fälle + einen separat verifizierten Develop-Dashboard-Fall. 115 Einträge `scientific_evidence=false`. Die V38-Bilanz nennt die 73 weiteren technischen Fälle, 231 übrigen Dispositionen, 170 bisher bearbeiteten Teilzeilen, tatsächlich divergierenden und negativen Befunde sowie klare Bedingungen für weitere Ausführung. 9/9 technische Proof-Checks nur im geprüften Scope, formale PAN-Fragen 0/2, keine unabhängige externe/menschliche wissenschaftliche Review oder EVID-Promotion. [V38-Quellenprovenienz und Befunde](ARCHIVKAMPAGNE_V38.md). Historische ältere Zwischenstände, ursprüngliche Daten/Reviews und Originalregister bleiben unverändert. Kein Eingriff in Main, Develop, Laufzeit oder Nutzer-PC.

Erneute lokale V38-Navigationsprüfung: 1.150 lokale Leserlinks und 453 Markdown-Abschnittsanker; 94/94 historische Prüfhashes, alle 310 Original-RQ-/H-/Claim-IDs und 340 ursprünglichen Abschnitte. Neu hinzugefügte XI-Abschnitte stehen vor dem Quellenapparat in eindeutiger Reihenfolge; die historische Quellenstruktur bleibt unberührt.

## Weiterhin erforderliche menschliche und wissenschaftliche Entscheidungen

1. Autor prüft die sprachliche und fachliche Interpretation der neuen Lesefassung. Vollständige satzweise Redline des Original-Detailbands kann separat im gewünschten Umfang erfolgen; die historische Edition bleibt unverändert und zitierbar.
2. Autoritative Liste von elf Forschungsrichtungen samt tatsächlichen Originalzuordnungen bereitstellen; nicht aus den vorhandenen zehn Quellenfamilien bzw. den elf Buchteilen ableiten.
3. Die konkrete V38-Pause (nur aktuell qualifizierter Scope beendet/gestoppt, nicht alle Experimente erledigt) durch Auflösung der verbliebenen tatsächlichen Blocker und vollständige Baseline-Aufarbeitung/Ausführung einschließlich tatsächlicher Reviews weiter bearbeiten; sämtliche Erkenntnisse integrieren. Keine vorgezogene Installation des Entwicklungsbereichs. Erst danach zusätzliche Entwicklungsexperimente auf eigener source-bound, ausdrücklich genehmigter Protokollbasis planen. Keine Resultate vorwegnehmen.
4. Unabhängige Replikation bleibt für die scoped akzeptierten internen Befunde offen. Weitere methodische und externe fachliche Prüfung der Monographie bleibt erforderlich. Die Software-Freigabe bzw. ihre DOI ersetzt diese Prüfung nicht.
5. Eine spätere offizielle Manuskriptedition mit Metadaten, Zitation und geänderter Publikationsnavigation benötigt eine eigene Entscheidung. Der aktuelle 1.8-Pointer wurde nicht geändert. Für ein öffentliches Website-/Reader-Deployment gilt ebenso eine gesonderte Entscheidung.
