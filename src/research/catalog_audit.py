"""Repository-wide audit for research-question and hypothesis references.

The audit is read-only. It discovers RQ/H identifiers in text files and compares
them with the canonical ResearchRegistry. Historical experiment/report files are
reported as references but are never rewritten or promoted automatically.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .registry import ResearchRegistry

# A registered token can prefix an underscore-delimited preregistered
# endpoint label. A plain word boundary backtracks and falsely truncates
# the registered identifier at its last hyphen.
RQ_PATTERN = re.compile(r"\bRQ-[A-Z0-9]+(?:-[A-Z0-9]+)+(?:\b|(?=_))")
H_PATTERN = re.compile(r"\bH-[A-Z0-9]+(?:-[A-Z0-9]+)+(?:\b|(?=_))")
_TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".yaml",
    ".yml",
    ".json",
    ".py",
    ".js",
    ".html",
    ".toml",
}
_SKIP_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "generated",
    "node_modules",
    "venv",
}


@dataclass(frozen=True, slots=True)
class ResearchReference:
    identifier: str
    kind: str
    path: str

    def to_dict(self) -> dict[str, str]:
        return {
            "identifier": self.identifier,
            "kind": self.kind,
            "path": self.path,
        }


@dataclass(frozen=True, slots=True)
class ResearchCatalogAudit:
    question_references: tuple[ResearchReference, ...]
    hypothesis_references: tuple[ResearchReference, ...]
    missing_questions: tuple[str, ...]
    missing_hypotheses: tuple[str, ...]
    link_issues: tuple[dict[str, str], ...]

    @property
    def clean(self) -> bool:
        problems = (
            self.missing_questions,
            self.missing_hypotheses,
            self.link_issues,
        )
        return not any(problems)

    def to_dict(self) -> dict[str, object]:
        question_refs = [item.to_dict() for item in self.question_references]
        hypothesis_refs = [item.to_dict() for item in self.hypothesis_references]
        return {
            "clean": self.clean,
            "question_reference_count": len(self.question_references),
            "hypothesis_reference_count": len(self.hypothesis_references),
            "missing_questions": list(self.missing_questions),
            "missing_hypotheses": list(self.missing_hypotheses),
            "link_issues": list(self.link_issues),
            "question_references": question_refs,
            "hypothesis_references": hypothesis_refs,
        }


def _is_pytest_collection(relative: str, text: str) -> bool:
    """A complete archived node-ID inventory is engineering metadata, not citations."""
    if not relative.startswith("research/reports/") or not relative.endswith(
        "-test-collection.txt"
    ):
        return False
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return False
    summary = re.fullmatch(r"(\d+) tests? collected in [0-9.]+s", lines[-1])
    return bool(
        summary
        and int(summary.group(1)) == len(lines) - 1
        and all(
            re.fullmatch(r"tests/[^\s]+\.py::[^\r\n]+", line) for line in lines[:-1]
        )
    )


def _reference_text(path: Path, text: str, root: Path, known: set[str]) -> str:
    # A local Markdown destination is a path, not a standalone identifier.
    # The label and linked document remain independently scanned.
    if path.suffix.lower() == ".md":

        def local_destination(match: re.Match[str]) -> str:
            target = (path.parent / match.group(1)).resolve()
            if (
                target.is_relative_to(root)
                and target.is_file()
                and target.suffix.lower() in _TEXT_SUFFIXES
            ):
                return "]()"
            return match.group(0)

        text = re.sub(
            r"\]\(([^()\s:#]+\.(?:json|md|yaml|yml|txt))\)", local_destination, text
        )

    # Expand explicit family shorthand only if every named hypothesis is registered.
    def expand_family(match: re.Match[str]) -> str:
        ids = [f"{match.group(1)}-{letter}" for letter in match.group(2).split("/")]
        if all(identifier in known for identifier in ids):
            return " ".join(ids)
        return match.group(0)

    return re.sub(
        r"\b(H-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d+) ([A-Z](?:/[A-Z])+)(?![A-Z/])",
        expand_family,
        text,
    )


def _repository_paths(root: Path) -> list[Path]:
    """Scan all tracked and nonignored worktree files, not local run caches.

    A real checkout (including linked worktrees) must use Git's authoritative
    inventory. Tracked ignored files remain in scope; an absent Git checkout,
    such as a clean export or small synthetic fixture, is scanned directly.
    """
    if not (root / ".git").exists():
        return sorted(root.rglob("*"))
    result = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
        ],
        check=True,
        capture_output=True,
        timeout=120,
    )
    paths = {root / name.decode("utf-8") for name in result.stdout.split(b"\0") if name}
    return sorted(path for path in paths if path.resolve().is_relative_to(root))


def audit_research_catalog(
    repo_root: Path,
    registry: ResearchRegistry | None = None,
) -> ResearchCatalogAudit:
    """Scan repository text and compare discovered identifiers with the registry."""

    root = repo_root.resolve()
    registry_dir = root / "research" / "registry"
    active_registry = registry or ResearchRegistry(registry_dir).load_all()
    question_refs: list[ResearchReference] = []
    hypothesis_refs: list[ResearchReference] = []
    found_questions: set[str] = set()
    found_hypotheses: set[str] = set()
    known_hypotheses = set(active_registry.hypotheses)

    for path in _repository_paths(root):
        if not path.is_file() or path.suffix.lower() not in _TEXT_SUFFIXES:
            continue
        if any(part in _SKIP_DIRS for part in path.parts):
            continue
        relative = path.relative_to(root).as_posix()
        # Derived inventories record file paths and classifications, not
        # citations. The document governance audit validates their source
        # inventory, and each underlying document is scanned independently.
        # Preserve the exact gate receipt exception for pytest node IDs too.
        if relative in {
            "docs/DOCUMENT_CATALOG.json",
            "research/RESEARCH_CATALOG.json",
            "tests/test_baseline.json",
        }:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if _is_pytest_collection(relative, text):
            continue
        text = _reference_text(path, text, root, known_hypotheses)
        for identifier in sorted(set(RQ_PATTERN.findall(text))):
            found_questions.add(identifier)
            question_refs.append(ResearchReference(identifier, "question", relative))
        for identifier in sorted(set(H_PATTERN.findall(text))):
            found_hypotheses.add(identifier)
            hypothesis_refs.append(
                ResearchReference(identifier, "hypothesis", relative)
            )

    known_questions = set(active_registry.questions)
    missing_questions = tuple(sorted(found_questions - known_questions))
    missing_hypotheses = tuple(sorted(found_hypotheses - known_hypotheses))
    return ResearchCatalogAudit(
        question_references=tuple(question_refs),
        hypothesis_references=tuple(hypothesis_refs),
        missing_questions=missing_questions,
        missing_hypotheses=missing_hypotheses,
        link_issues=tuple(active_registry.link_issues()),
    )


__all__ = [
    "H_PATTERN",
    "RQ_PATTERN",
    "ResearchCatalogAudit",
    "ResearchReference",
    "audit_research_catalog",
]
