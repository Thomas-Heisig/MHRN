#!/usr/bin/env python3
"""Deterministically materialize editorial navigation, not scientific projections.

Read only public pinned source objects; never edit a registry, result, freeze or
publication pointer. The generated index is not a new experiment or authority.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
REG = ROOT / "research/registry"
PRIOR = OUT.parent / "2026-12-29_recursive-epistemics_revision-candidate"
OLD = OUT.parent / "2026-09-17_recursive-epistemics_v1.8"
BASE = "a72c38c984a7e1309599dddaa81b0df82d048b3b"
ROMANS = "I II III IV V VI VII VIII IX X XI".split()
CHAPTERS = [
    "i-fragestellung-und-entstehung",
    "ii-entwicklung-des-forschungsobjekts",
    "iii-modell-architektur-und-funktion",
    "iv-empirische-untersuchungen-und-befunde",
    "v-instrumente-zustand-und-technische-verifikation",
    "vi-erkenntnismethode-und-fehlerkorrektur",
    "vii-quellen-originalität-und-verantwortung",
    "viii-philosophie-ethik-und-sicherheitsgrenzen",
    "ix-theorie-der-rekursiven-epistemik",
    "x-synthese-und-kritische-diskussion",
    "xi-forschungslandschaft-und-offene-entscheidungen",
]
FAMILIES = [
    ("questions.yaml", "Grundlagen und Querschnitt", "III/IV/V/VI/VII/VIII"),
    ("questions.empirical.yaml", "Empirische Prüfung", "IV/V"),
    ("questions.gateway.yaml", "Gateway, Lernen und digitaler Sinn", "III/IV/XI"),
    ("questions.msba.yaml", "Modalitätsspezifische Bahnarchitektur", "III/IV"),
    ("questions.connectome.yaml", "Connectome und Embodiment", "III/IV/XI"),
    (
        "questions.behavior_memory.yaml",
        "Verhalten, Gedächtnis und Weltmodell",
        "III/IV/XI",
    ),
    (
        "questions.cognition.yaml",
        "Kognition, Methoden- und Welfare-Grenzen",
        "III/VI/VIII/IX/XI",
    ),
    (
        "questions.acceleration.yaml",
        "Beschleunigung und Ausführungsverträge",
        "III/V/XI",
    ),
    ("questions.safety.yaml", "Autonomie und Sicherheit", "VIII"),
    ("questions.meta.yaml", "Meta-Forschung und KI-Methodik", "VI/VII/IX"),
    ("philosophical_questions_claims.yaml", "Philosophische Fragen", "VIII/IX"),
]


def load(p: Path):
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def source(p: Path) -> str:
    return f"[{p.name}](../../../{rel(p)})"


def flat(value) -> str:
    return " ".join(str(value).split()).replace("|", "\\|")


def assert_preserved():
    manifest = json.loads((PRIOR / "manifest.json").read_text())
    verified = {}
    for key in ("input_registry_sha256", "original_edition_sha256", "output_sha256"):
        count = 0
        for name, expected in manifest[key].items():
            target = (PRIOR if key == "output_sha256" else ROOT) / name
            if sha(target) != expected:
                raise ValueError(f"Pinned source changed: {target}")
            count += 1
        verified[key] = count
    assert load(REG / "directions.yaml")["status"] == "awaiting_canonical_source"
    directions = load(REG / "directions.yaml")
    assert directions["expected_count"] == 11 and directions["directions"] == []
    assert directions["assignments"] == {}
    return verified


def write_or_check(path: Path, text: str, check: bool) -> None:
    if check:
        if path.read_text(encoding="utf-8") != text:
            raise ValueError(f"Generated editorial index differs: {path.name}")
    else:
        path.write_text(text, encoding="utf-8")


def build_topics(check: bool = False):
    paths = {REG / name for name, _, _ in FAMILIES}
    assert paths == set(REG.glob("questions*.yaml")) | {
        REG / "philosophical_questions_claims.yaml"
    }
    ph = load(REG / "philosophical_questions_claims.yaml")
    q = [
        (REG / name, row)
        for name, _, _ in FAMILIES
        for row in (
            ph["research_questions"]
            if name.startswith("philosophical")
            else load(REG / name)
        )
    ]
    h = [(p, row) for p in sorted(REG.glob("hypotheses*.yaml")) for row in load(p)]
    c = [(REG / "claims.yaml", row) for row in load(REG / "claims.yaml")] + [
        (REG / "philosophical_questions_claims.yaml", row) for row in ph["claims"]
    ]
    ids = [row["id"] for _, row in q + h + c]
    assert len(set(ids)) == len(ids) == 310
    assert len(q) == 136 and len(h) == 155 and len(c) == 19
    qids = {row["id"] for _, row in q}
    assert all(row["research_question"] in qids for _, row in h + c)
    ordinary = [row for p, row in q if p.name.startswith("questions")]
    assert len(ordinary) == 127 and len({row["domain"] for row in ordinary}) == 93
    text = [
        "# Themenregister — alle Forschungsziele im Originalwortlaut",
        "",
        f"**Redaktionelle Navigation. Quellenstand: `{BASE}`.** Kein neues kanonisches Register, keine Freigabe und keine Änderung von DATA/EVID. Die 127 regulär registrierten und neun separat philosophischen Fragen, 155 Hypothesen und 19 Claims sind vollständig dargestellt. Die 93 unterschiedlichen regulären `domain`-Werte werden unverändert beibehalten; eine Sortierung nach bestehenden Quelldateien ist keine kanonische Richtungsbestimmung. Das menschlich definierte [Richtungsregister](../../registry/directions.yaml) bleibt `awaiting_canonical_source` (elf erwartete Einträge, leere Liste).",
        "",
        "[Zur Leseführung](README.md) · [Monographische Lesefassung](MANUSCRIPT.md) · [Vollständiger früherer, hier bytegleich bestätigter Registerexport](../2026-12-29_recursive-epistemics_revision-candidate/GOAL_INVENTORY.json) · [Sequenzieller RQ-Fahrplan mit ursprünglichen Protokollbindungen und offenen Lücken](../2026-12-29_recursive-epistemics_revision-candidate/RESEARCH_ROADMAP.md)",
        "",
        "Die Originaltexte und Rohstatuswerte werden aus den YAML-Feldern übernommen; lediglich Whitespace der Zeilenumbrüche und Markdown-Tabellentrenner sind für Lesbarkeit normalisiert. EVID-Verweise stammen aus den jeweiligen Originalfeldern, nicht aus dieser redaktionellen Zuordnung. Hypothesen und Claims sind nach ihrer expliziten `research_question`-Bindung gruppiert; andere Verweise der RQ-Felder bleiben als Original-IDs sichtbar. Eine fehlende Bindung wird nicht ergänzt. Alle Originalfelder, einschließlich Literatur, Antwort, Relevanz, Mindestläufe und geforderte Evidenz, bleiben über die Quelle und den bytegleich geprüften vollständigen Export erreichbar.",
        "",
        "## Quellenfamilien und Leseorte (nicht Forschungsrichtungen)",
        "",
        "| Quelldatei | Redaktioneller Leseort | Fragen |",
        "| --- | --- | ---: |",
    ]
    for name, title, chapters in FAMILIES:
        subset = [row for p, row in q if p.name == name]
        links = ", ".join(
            f"[{rom}](MANUSCRIPT.md#{CHAPTERS[ROMANS.index(rom)]})"
            for rom in chapters.split("/")
        )
        text.append(f"| {source(REG / name)} · {title} | {links} | {len(subset)} |")
    for name, title, chapters in FAMILIES:
        subset = [row for p, row in q if p.name == name]
        text += [
            "",
            f"## {title}",
            "",
            f"Quelle: {source(REG / name)} · {len(subset)} unveränderte Fragepositionen.",
            "",
        ]
        for row in subset:
            identifier = row["id"]
            text += [
                f"### {identifier}",
                "",
                flat(row["question"]),
                "",
                f"**Originaldomain:** {flat(row['domain'])} · **Status:** `{row['status']}` · **EVID laut Frage:** {', '.join(row.get('evidence', [])) or 'keine eingetragen'}. "
                f"**RQ-Hypothesenverweise laut Quelle:** {', '.join(row.get('hypotheses', [])) or 'keine angegeben'}.",
                "",
            ]
            if row.get("relevance"):
                text += [f"**Begründung im Register:** {flat(row['relevance'])}", ""]
            for path, obj in h:
                if obj.get("research_question") == identifier:
                    text += [
                        f"- **{obj['id']}** (`{obj['status']}`; EVID: {', '.join(obj.get('evidence', [])) or 'keine eingetragen'}): {flat(obj['hypothesis'])} — {source(path)}."
                    ]
            for path, obj in c:
                if obj.get("research_question") == identifier:
                    text += [
                        f"- **{obj['id']}** (`{obj['status']}`): {flat(obj['claim'])} — {source(path)}."
                    ]
            text.append("")
    syn = json.loads((OLD / "sources/synthesis_claims.json").read_text())
    assert len(syn) == 7
    text += [
        "## Gesonderte Syntheseclaims der Edition 1.8",
        "",
        "Diese sieben historischen Aussagen sind keine neuen kanonischen Claim-IDs; die originalen englischen Sätze, Status- und Revisionskriterien bleiben erhalten.",
        "",
    ]
    for obj in syn:
        text += [
            f"- **{obj['id']}** (`{obj['status']}`): {flat(obj['statement'])} Revisionskriterium: {flat(obj['revision_criterion'])}."
        ]
    text += [
        "",
        f"Quelle: {source(OLD / 'sources/synthesis_claims.json')}. Historische ursprüngliche zusätzliche Frage-/Hypothesenpositionen: [HISTORICAL_GOALS.json](../2026-12-29_recursive-epistemics_revision-candidate/HISTORICAL_GOALS.json). Die neue Gatter- und Aktivitätsfrage in der Lesefassung sind explizite Vorschläge ohne Registry-ID; sie ersetzen keines dieser Ziele.",
        "",
    ]
    write_or_check(OUT / "THEMENREGISTER.md", "\n".join(text), check)
    return {
        "ordinary_questions": len(ordinary),
        "philosophical_questions": len(q) - len(ordinary),
        "ordinary_domains": len({row["domain"] for row in ordinary}),
        "hypotheses": len(h),
        "claims": len(c),
        "synthesis_claims": len(syn),
        "unique_registry_ids": len(ids),
    }


def build_crosswalk(check: bool = False):
    rows = json.loads((PRIOR / "SECTION_CROSSWALK.json").read_text())["sections"]
    assert len(rows) == 340
    text = [
        "# Lückenloser Kapitel- und Abschnittsnachweis",
        "",
        f"**Redaktionelle Zuordnung zum Quellenstand `{BASE}`.** Die 340 Originalüberschriften der elf Teile wurden bytegleich anhand der vorherigen Revisionsakte überprüft. Die nachstehende Liste verbindet jeden historischen Abschnitt mit der neuen monographischen Lesefassung und einem direkten Abschnitt im ungekürzten, annotierten Detailband. Die Originaltexte und Abschnittsnummern bleiben vollständig erhalten; die Verlinkung ist keine neue inhaltliche Autorität oder Zertifizierung jedes historischen Satzes.",
        "",
        "[Leseführung](README.md) · [Manuskript](MANUSCRIPT.md) · [ungekürzter Detailband](../2026-12-29_recursive-epistemics_revision-candidate/DETAIL_MANUSCRIPT.md) · [ursprünglicher exakter Abschnittsnachweis](../2026-12-29_recursive-epistemics_revision-candidate/SECTION_CROSSWALK.md)",
        "",
    ]
    for index, roman in enumerate(ROMANS, 1):
        part = [r for r in rows if r["reading_part"] == index]
        assert len({r["source"] for r in part}) == 1
        p = ROOT / part[0]["source"]
        orig = p.read_text(encoding="utf-8").splitlines()
        for row in part:
            assert orig[row["line"] - 1] == "#" * row["level"] + " " + row["heading"]
        text += [
            f"## Teil {roman}",
            "",
            f"[{p.name}](../../../{rel(p)}) · [{len(part)} Originalüberschriften im Detailband](../2026-12-29_recursive-epistemics_revision-candidate/DETAIL_MANUSCRIPT.md#detail-{roman.lower()}) · [Lesefassung Teil {roman}](MANUSCRIPT.md#{CHAPTERS[index-1]}) · SHA-256 `{sha(p)}`.",
            "",
            "| Zeile | Historische Überschrift (vollständiger Wortlaut) |",
            "| ---: | --- |",
        ]
        for row in part:
            anchor = (
                f"detail-{roman.lower()}"
                if row["line"] == 1
                else f"source-{roman.lower()}-{row['line']}"
            )
            heading = (
                row["heading"]
                .replace("|", "\\|")
                .replace("[", "\\[")
                .replace("]", "\\]")
            )
            text.append(
                f"| {row['line']} | [{heading}](../2026-12-29_recursive-epistemics_revision-candidate/DETAIL_MANUSCRIPT.md#{anchor}) |"
            )
        text.append("")
    write_or_check(OUT / "KAPITELNACHWEIS.md", "\n".join(text), check)
    return {"original_sections": len(rows), "chapters": len(ROMANS)}


def markdown_anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    anchors = set(re.findall(r"<(?:a|span)\b[^>]*(?:id|name)=[\"']([^\"']+)", text))
    counts: Counter[str] = Counter()
    for line in text.splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*$", line)
        if match is None:
            continue
        label = (
            re.sub(r"<[^>]+>", "", match.group(1))
            .lower()
            .replace(" ", "-")
            .replace("`", "")
        )
        slug = "".join(
            c for c in label if c in "-_" or unicodedata.category(c)[0] in "LNM"
        )
        repeat = counts[slug]
        counts[slug] += 1
        anchors.add(f"{slug}-{repeat}" if repeat else slug)
    return anchors


def verify_local_reader_links() -> dict[str, int]:
    """Check only this revision and its four root entry points, incl. image paths."""
    files = [
        ROOT / "README.md",
        ROOT / "docs/README.md",
        ROOT / "research/README.md",
        ROOT / "research/publications/README.md",
        *sorted(OUT.glob("*.md")),
    ]
    pattern = re.compile(r"(?<!\\)\]\(([^ )]+)(?:\s+\"[^\"]*\")?\)")
    anchors: dict[Path, set[str]] = {}
    links_checked = 0
    anchors_checked = 0
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in pattern.finditer(line):
                target = match.group(1)
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                resolved = (
                    (path.parent / unquote(parsed.path)).resolve()
                    if parsed.path
                    else path
                )
                if not resolved.is_relative_to(ROOT) or not resolved.exists():
                    raise ValueError(
                        f"Broken or external local path {path.name}:{number}: {target}"
                    )
                links_checked += 1
                if (
                    parsed.fragment
                    and resolved.is_file()
                    and resolved.suffix.lower() == ".md"
                ):
                    anchors_checked += 1
                    if resolved not in anchors:
                        anchors[resolved] = markdown_anchors(resolved)
                    if unquote(parsed.fragment) not in anchors[resolved]:
                        raise ValueError(
                            f"Unknown Markdown anchor {path.name}:{number}: {target}"
                        )
    return {
        "local_reader_links": links_checked,
        "local_markdown_anchors": anchors_checked,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare generated indices without rewriting them",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            {
                "pinned_source_check": assert_preserved(),
                "registry": build_topics(args.check),
                "crosswalk": build_crosswalk(args.check),
                "navigation": verify_local_reader_links(),
                "scientific_evidence": False,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
