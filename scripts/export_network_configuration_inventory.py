"""Export a source-bound, read-only MHRN configuration inventory.

Run from repository root. The report separates actual validated options,
registry entries, and source-discovered declarations/read sites.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from src.playground.network_configurator import configuration_catalog


def inventory(root: Path) -> tuple[list[dict[str, str]], dict[str, Any]]:
    cat = configuration_catalog()
    rows: list[dict[str, str]] = []

    def add(group: str, option: str, detail: object, source: str, status: str) -> None:
        rows.append(
            {
                "group": group,
                "option": option,
                "detail": str(detail),
                "source": source,
                "status": status,
            }
        )

    engines = cat["engines"]
    for name, kind in engines["core"]["declared"].items():
        add(
            "Core validated declarations",
            name,
            kind,
            "src/config/loader.py",
            "declared; loader/subsystem validation",
        )
    template_keys: dict[str, list[str]] = engines["core"]["template_keys"]
    for name in sorted({key for keys in template_keys.values() for key in keys}):
        add(
            "Core YAML template keys",
            name,
            "",
            "; ".join(file for file, keys in template_keys.items() if name in keys),
            "observed template key; check effective loader receipt",
        )
    for item in engines["core"]["neuron_models"]:
        add(
            "Core neuron model",
            item["model"],
            item["family"],
            "src/core/neuron_models.py",
            "implemented Core",
        )
    for field, info in engines["playground"]["fields"].items():
        detail = info["type"]
        if info.get("transient_only"):
            detail += "; transient only"
        else:
            detail += f"; default={info['default']!r}"
        add(
            "Playground settings",
            field,
            detail,
            "src/playground/models.py",
            "declared; existing validator",
        )
    registry = engines["playground"]["registries"]
    for name, values in registry.items():
        if isinstance(values, list):
            for entry in values:
                if isinstance(entry, dict):
                    label = entry.get("name", entry.get("id", "unnamed"))
                    detail = entry.get("label", entry.get("note", ""))
                    if "parameters" in entry:
                        detail = f"{detail}; parameters={entry['parameters']}"
                    status = entry.get("execution_status", "catalog description")
                else:
                    label, detail, status = str(entry), "", "catalog description"
                add(
                    "Playground registry: " + name,
                    label,
                    detail,
                    "src/playground/service.py",
                    status,
                )
        elif isinstance(values, dict):
            for key, entry in values.items():
                detail = ""
                if isinstance(entry, list):
                    detail = f"{len(entry)} entries (see JSON catalog)"
                    for x in entry:
                        if isinstance(x, dict):
                            label = x.get(
                                "name", x.get("id", x.get("label", "unnamed"))
                            )
                            add(
                                f"Playground registry: {name}.{key}",
                                label,
                                x.get("description", x.get("note", "")),
                                "src/playground/service.py",
                                x.get("execution_status", "catalog description"),
                            )
                        elif isinstance(x, str):
                            add(
                                f"Playground registry: {name}.{key}",
                                x,
                                "",
                                "src/playground/service.py",
                                "catalog description",
                            )
                elif isinstance(entry, dict):
                    detail = ", ".join(sorted(entry))
                elif isinstance(entry, (str, bool, int, float)):
                    detail = str(entry)
                add(
                    f"Playground catalog: {name}",
                    key,
                    detail,
                    "src/playground/service.py",
                    "descriptor; not a new execution route",
                )
    for key, value in engines["binary_lut"]["fields"].items():
        add(
            "Binary LUT R1",
            key,
            value,
            "src/playground/lut_reference.py",
            "local CPU reference, no formal experiment",
        )
    for key, value in engines["fuzzy_lut"]["schema"]["properties"].items():
        add(
            "Fuzzy LUT R2/R3",
            key,
            value,
            "src/playground/fuzzy_lut_config.py",
            "local CPU reference, no formal experiment",
        )

    def component_fields(desc, prefix=""):
        for key, value in desc["fields"].items():
            name = prefix + key
            if "fields" in value:
                yield from component_fields(value, name + ".")
            else:
                yield name, value

    for name, desc in cat["existing_component_contracts"].items():
        for key, value in component_fields(desc):
            add(
                "Existing biophysical component",
                name + "." + key,
                value,
                desc["source"],
                desc["execution_status"],
            )
    extensions = cat["experimental_extension_contract"]
    for name, desc in extensions["groups"].items():
        if name == "neuromodulator_channel":
            for channel in extensions["neuromodulator_types"]:
                for key, value in desc["default"].items():
                    add(
                        "Experimental biophysics",
                        channel + "." + key,
                        value,
                        "src/playground/extended_biophysics.py",
                        "CPU reference; integration required",
                    )
        else:
            for key, value in desc["default"].items():
                add(
                    "Experimental biophysics",
                    name + "." + key,
                    value,
                    "src/playground/extended_biophysics.py",
                    "configuration contract; check module capability",
                )
    for op in cat["signal_gate_contract"]["operations"]:
        add(
            "Signal-gate operations",
            op["id"],
            op,
            "src/playground/signal_gate_graph.py",
            "CPU reference" if op["cpu_reference"] else "adapter required",
        )

    # Discover config-specific declarations, CLI options and direct reads.
    # This layer is explicitly not a claim that every source field is editable.
    class_pattern = re.compile(
        r"(Config|Settings|Options|Parameters|Profile|Policy|Preset|Schema)$"
    )
    receiver_pattern = re.compile(r"(config|cfg|settings|params|options|policy)", re.I)
    sensitive = re.compile(r"(password|secret|token|credential|api.?key|payload)", re.I)
    trees = (
        sorted((root / "src").rglob("*.py"))
        + sorted((root / "mhrn_playground").rglob("*.py"))
        + sorted((root / "scripts").rglob("*.py"))
    )
    for path in trees:
        relative = path.relative_to(root).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        except (SyntaxError, UnicodeError) as exc:
            add(
                "Source inventory parse warning",
                relative,
                type(exc).__name__,
                relative,
                "unreadable",
            )
            continue
        for node in ast.walk(tree):
            source = f"{relative}:{getattr(node, 'lineno', 0)}"
            if isinstance(node, ast.ClassDef) and class_pattern.search(node.name):
                for member in node.body:
                    if isinstance(member, ast.AnnAssign) and isinstance(
                        member.target, ast.Name
                    ):
                        name = f"{node.name}.{member.target.id}"
                        annotation = ast.unparse(member.annotation)
                        add(
                            "Source configuration type fields",
                            name,
                            annotation,
                            f"{relative}:{member.lineno}",
                            "source declaration; audit consumer",
                        )
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "add_argument":
                    flags = [
                        str(x.value)
                        for x in node.args
                        if isinstance(x, ast.Constant) and isinstance(x.value, str)
                    ]
                    if flags:
                        choices = next(
                            (
                                ast.unparse(x.value)
                                for x in node.keywords
                                if x.arg == "choices"
                            ),
                            "",
                        )
                        add(
                            "CLI arguments",
                            " / ".join(flags),
                            choices,
                            source,
                            "source-declared CLI option; command-specific",
                        )
                elif node.func.attr in ("get", "setdefault") and node.args:
                    key = node.args[0]
                    if isinstance(key, ast.Constant) and isinstance(key.value, str):
                        receiver = ast.unparse(node.func.value)
                        if receiver_pattern.search(receiver):
                            add(
                                "Runtime configuration read sites",
                                f"{receiver}.{key.value}",
                                (
                                    "sensitive/payload; value omitted"
                                    if sensitive.search(key.value)
                                    else ""
                                ),
                                source,
                                "candidate key read; confirm authority",
                            )
            if relative == "src/playground/models.py" and isinstance(node, ast.If):
                condition = ast.unparse(node.test)
                if "self." in condition and not sensitive.search(condition):
                    add(
                        "Playground validation conditions",
                        condition,
                        "condition tested by source",
                        source,
                        "source validation rule",
                    )
    rows.sort(key=lambda item: (item["group"], item["option"], item["source"]))
    return rows, cat


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    rows, catalog = inventory(root)
    args.out.mkdir(parents=True, exist_ok=True)
    count = Counter(row["group"] for row in rows)
    csv_path = args.out / "MHRN-Konfiguration-Vollinventar.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["group", "option", "detail", "source", "status"],
            delimiter=";",
        )
        writer.writeheader()
        writer.writerows(rows)
    (args.out / "MHRN-Netzwerk-Konfigurationskatalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# MHRN – vollständiges quellcodebasiertes Konfigurationsinventar",
        "",
        "Stand: isolierter Entwicklungszweig, 01.01.2027.",
        "",
        "Erfasst: tatsächliche Core-/Playground-Verträge, registrierte Wahlwerte,",
        "LUT-Erweiterungen, YAML-Vorlagen, deklarierte Konfigurationsklassen, CLI und",
        "statisch erkennbare Laufzeit-Lesestellen. Kein Experiment gestartet.",
        "Deklaration oder Lesestelle bedeutet nicht zwangsläufig operative Unterstützung.",
        "Dubletten über mehrere Quellen bleiben absichtlich nachvollziehbar.",
        "",
        "## Anzahl je Kategorie",
        "",
    ]
    lines += [f"- {name}: {number}" for name, number in sorted(count.items())]
    lines += [
        "",
        f"**Gesamt: {len(rows)} Quellzeilen/Einträge** (nicht verschiedene ausführbare Features).",
        "",
        "## Vollständige Liste der tatsächlichen Konfigurationen und Registry-Werte",
        "",
    ]
    previous = ""
    for row in rows:
        if row["group"] in {
            "Source configuration type fields",
            "CLI arguments",
            "Runtime configuration read sites",
            "Playground validation conditions",
        }:
            continue
        if row["group"] != previous:
            previous = row["group"]
            lines += ["", "### " + previous, ""]
        lines.append(
            "- `"
            + row["option"].replace("`", "'")
            + "` — "
            + row["detail"].replace("\n", " ")
            + " ["
            + row["status"]
            + "]"
        )
    lines += [
        "",
        "## Weitere direkt aus dem Code ermittelte Felder, CLI und Lesestellen",
        "",
        "Alle einzeln, mit Quelle und Einordnung, in der CSV-Datei. Sie werden nicht stillschweigend als konfigurierbar ausgegeben.",
    ]
    (args.out / "MHRN-Konfiguration-Uebersicht.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(json.dumps({"total": len(rows), "groups": dict(count)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
