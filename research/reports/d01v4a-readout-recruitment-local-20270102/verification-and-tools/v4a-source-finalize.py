from pathlib import Path
import sys
r=Path(sys.argv[1]);p=r/'src/research/d01_readout_recruitment_runner.py';t=r/'tests/test_d01_readout_recruitment_runner.py'
def rep(s,a,b):assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=p.read_text(encoding='utf-8');s=rep(s,'    "test_v4a_native_sentinel_and_recount",','    "test_v4a_native_sentinel_and_recount",\n    "test_v4a_seed_receipt_rejects_collision_or_mutation",');s=rep(s,'def freeze(junit: Path, commit_sha: str, out: Path) -> str:', '''def seed_receipt(path: Path) -> dict[str, Any]:
    require(path.is_file() and not path.is_symlink(), "seed receipt missing or indirect")
    resolved=path.resolve(strict=True)
    require(not resolved.is_relative_to(ROOT), "seed receipt must be local external metadata")
    value=d03.read_json(resolved)
    require(value.get("classification")=="READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA" and value.get("seeds")==list(f.SEEDS) and value.get("invalid")==[] and value.get("collisions")==[] and type(value.get("unique_parsed_metadata")) is int and value["unique_parsed_metadata"]>=534,"seed receipt does not establish collision-free local scope")
    return {"path":str(resolved),"sha256":d03.file_hash(resolved),"unique_parsed_metadata":value["unique_parsed_metadata"]}


def freeze(junit: Path, commit_sha: str, out: Path, seed_check: Path) -> str:''');s=rep(s,'            "sentinel": sentinel(),','            "sentinel": sentinel(),\n            "seed_receipt": seed_receipt(seed_check),');s=rep(s,'    require(packet["sentinel"] == sentinel(), "engineering sentinel changed")','    require(packet["sentinel"] == sentinel(), "engineering sentinel changed")\n    seed_check=packet["seed_receipt"]\n    require(seed_receipt(Path(seed_check["path"]))==seed_check,"seed receipt changed")');s=rep(s,'    (output / "frozen.json").write_bytes(frozen.read_bytes())','    (output / "frozen.json").write_bytes(frozen.read_bytes())\n    (output / "seed-check.json").write_bytes(Path(seed_check["path"]).read_bytes())\n    require(d03.file_hash(output/"seed-check.json")==seed_check["sha256"],"seed receipt changed during archival")');s=rep(s,'    make.add_argument("--out", type=Path, required=True)','    make.add_argument("--out", type=Path, required=True)\n    make.add_argument("--seed-check", type=Path, required=True)');s=rep(s,'print(freeze(args.junit, args.commit, args.out))','print(freeze(args.junit, args.commit, args.out, args.seed_check))');p.write_text(s,encoding='utf-8');s=t.read_text(encoding='utf-8');s+='''\n\ndef test_v4a_seed_receipt_rejects_collision_or_mutation(tmp_path):
    path=tmp_path/"seed.json"
    value={"classification":"READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA","seeds":list(r.f.SEEDS),"invalid":[],"collisions":[],"unique_parsed_metadata":587}
    path.write_text(json.dumps(value),encoding="utf-8")
    before=r.seed_receipt(path)
    path.write_text(json.dumps(value,indent=2),encoding="utf-8")
    assert r.seed_receipt(path)!=before
    value["collisions"]=[{"seed":41401}]
    path.write_text(json.dumps(value),encoding="utf-8")
    with pytest.raises(ValueError,match="collision-free"):
        r.seed_receipt(path)
''';t.write_text(s,encoding='utf-8')
doc=r/'docs/08-roadmap/D01-V4A-READOUT-RECRUITMENT.md';assert not doc.exists();doc.write_text('''# D01-V4a – prospektive Rekrutierung des nativen Readouts

Stand 02.01.2027, vor formaler Ausführung. Diese Definition ist ein neuer, ergebnisoffener Versuch; sie ändert D01-V3 nicht. Keine EVID-Freigabe. Quellvertrag: `src/research/d01_readout_recruitment_plan.py`, kanonischer SHA-256 `ebece0554e138ed134113c3faa68b28957a3c06d5bdd3a976cb61fc7b4350648`.

## Frage und Versuchsgrenze
Erhöht ein vorab festgelegtes längeres Lernbudget die zuverlässige Rekrutierung nativer AND-Ausgaben bei unverändertem Originalgraphen und kontrollierter XOR/OR-Funktion? Das ist ein Test nativer Reward-Modulation in einer fest konstruierten Merkmalsbasis, nicht autonomer Strukturbildung, allgemeiner Intelligenz oder CUDA-Lernparität.

## Fester Aufbau
- 38 Neuronen, 224 Kanten, 96 plastische Ausgabekanten; 128 Sensorkanten bleiben unverändert. V3-Membran, Synapsen- und Reward-Parameter einschließlich negativem Gleichstand bleiben fest.
- 12 neue Seeds 41401–41412; kollisionsfreie lokale Metadatenprüfung wird vor Freeze separat gehasht. Keine Ersetzung. 80 vs. 160 balancierte Epochen, exakt gleiche ersten 80 Stimulus- und, bei learn/off/zero, native Rohzeilen; random-label/Yoke separat pro Budget, vollständig balanciert bzw. exakt dosisgematcht.
- AND, OR, XOR und fünf Bedingungen learn, learning-off, zero, yoked und random-label. Kein Target im Forward-Pfad. Zwei gepaarte Holdouts A und B, je 48, identisch in beiden Budgets und ohne Reward, Exploration oder Lernupdates; bekannte Wahrheitstabellenzeilen, neue Timing- und Ausfallmuster.
- 360 Arme, 172.800 Trainingsepisoden, 34.560 Holdout-Episoden, insgesamt 207.360 Episoden × 12 native Ticks = 2.488.320. 4 GiB freier Host-RAM, 8 GiB freier Plattenspeicher, 2 h Höchstzeit. Bei Fehler/Stopp alle Teilmessungen erhalten; keine willkürliche Wiederholung, keine Selektion.

## Vorab festgelegte Auswertung
Primär 160 Epochen, A: je Seed und Aufgabe learn ≥44/48, off ≤23/48, random ≤28/48 und vier einseitige seed-gepaarte XOR-Kontraste gegen alle Kontrollen (exakter Sign-Flip, Holm 0,05). Alle Kriterien gemeinsam erforderlich. Sekundär AND lernen: A Abnahme der wirklich vollständig stummen Ausgaben, B Zunahme korrekter Ausgaben, je einseitiger seed-gepaarter exakter Sign-Flip, Holm-Korrektur separat über zwei Tests. Nicht mit Abstention bei Gleichstand verwechseln. Alle Scores, Rohspikes, per-row silence und Fehlerfälle aufbewahren. Nicht signifikant bedeutet nicht äquivalent.

## Engineering vor Lauf
Separater Quellstand, vollständige lokale Regression und exakte JUnit-Bindung; 6 unbewertete Sentinel-Fälle auf Seeds 61401/61402 mit je 12 Ticks, keinen Eingang oder 400.0 aktuelle Einheit an Ausgangsrail 0 bzw. 1 in Tick 0. Nur bei tatsächlich passender nativer Ausgabespur und unveränderten Gewichten. Seed-Check und vollständiger Plan in einmalig verbrauchbarem Freeze. Rohdatenrekonstruktion von Spike-IDs, Aktionen, Reward und sparsem Gewichtszustand mit erster/letzter nativer Replay, vollständiger Prefix-SHA-Vergleich. Nach Lauf unabhängige Nachzählung und begrenzte Interpretation bevor EVID möglich.
''',encoding='utf-8')