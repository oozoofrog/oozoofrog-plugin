#!/usr/bin/env python3
"""Deterministic inventory of unstructured agent-facing text files in a repository."""
from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    "target",
    ".build",
    "DerivedData",
    ".tox",
}

ROOT_INSTRUCTION_NAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "COPILOT.md",
    "CONTEXT.md",
}

SINGLE_RULE_FILES = {
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
    ".github/copilot-instructions.md",
}

AGENT_RULE_PREFIXES = (
    ".cursor/rules/",
    ".claude/rules/",
    ".gemini/rules/",
)

ARCH_DOC_NAMES = {
    "ARCHITECTURE.md",
    "SPEC.md",
    "DESIGN.md",
    "CONTRIBUTING.md",
    "README.md",
}

TEXT_EXTENSIONS = {".md", ".mdx", ".mdc", ".txt", ".rst"}


@dataclass(frozen=True)
class InventoryEntry:
    path: str
    category: str
    bytes: int
    lines: int
    approx_tokens: int
    tracked: bool | None


def _git_tracked_set(root: Path) -> set[str] | None:
    try:
        proc = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=root,
            capture_output=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    raw = proc.stdout.decode("utf-8", errors="replace")
    return {item for item in raw.split("\0") if item}


def classify_path(rel_posix: str) -> str | None:
    """Return the agent-facing text category for a repo-relative POSIX path, or None."""
    parts = rel_posix.split("/")
    name = parts[-1]
    suffix = Path(name).suffix.lower()

    if name in ROOT_INSTRUCTION_NAMES:
        return "root_instructions"

    if rel_posix in SINGLE_RULE_FILES or any(rel_posix.startswith(p) for p in AGENT_RULE_PREFIXES):
        return "agent_rules"

    if name == "SKILL.md":
        return "skill_entry"

    # Reference/template markdown inside a skill directory (e.g. skills/<name>/references/...)
    if "skills" in parts and suffix in TEXT_EXTENSIONS:
        skills_idx = parts.index("skills")
        if len(parts) >= skills_idx + 3:
            if "references" in parts[skills_idx + 1 :]:
                return "skill_reference"
            return "skill_extra_doc"

    if rel_posix.startswith(".claude/") or rel_posix.startswith(".gemini/") or rel_posix.startswith(".agents/"):
        if suffix in TEXT_EXTENSIONS:
            return "agent_rules"

    if rel_posix.startswith("docs/") and suffix in TEXT_EXTENSIONS:
        return "architecture_spec"

    if len(parts) == 1 and (name in ARCH_DOC_NAMES or (name.startswith("README.") and suffix == ".md")):
        return "architecture_spec"

    if name in {"ARCHITECTURE.md", "SPEC.md", "DESIGN.md"}:
        return "architecture_spec"

    return None


def _matches_any(rel_posix: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel_posix, pat) for pat in patterns)


def scan_repository(root: Path, excludes: list[str] | None = None) -> dict[str, object]:
    root = root.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Repository root is not a directory: {root}")

    exclude_patterns = excludes or []
    tracked = _git_tracked_set(root)
    entries: list[InventoryEntry] = []

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(
            d
            for d in dirnames
            if d not in IGNORED_DIRS and not (Path(dirpath) / d).is_symlink()
        )
        for filename in sorted(filenames):
            full = Path(dirpath) / filename
            if full.is_symlink() or not full.is_file():
                continue
            rel_posix = full.relative_to(root).as_posix()
            if _matches_any(rel_posix, exclude_patterns):
                continue
            category = classify_path(rel_posix)
            if category is None:
                continue
            data = full.read_bytes()
            text = data.decode("utf-8", errors="replace")
            line_count = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
            approx_tokens = math.ceil(len(text) / 4) if text else 0
            entries.append(
                InventoryEntry(
                    path=rel_posix,
                    category=category,
                    bytes=len(data),
                    lines=line_count,
                    approx_tokens=approx_tokens,
                    tracked=(rel_posix in tracked) if tracked is not None else None,
                )
            )

    entries.sort(key=lambda e: (-e.bytes, e.path))

    by_category: dict[str, dict[str, int]] = {}
    for entry in entries:
        bucket = by_category.setdefault(
            entry.category, {"files": 0, "bytes": 0, "lines": 0, "approx_tokens": 0}
        )
        bucket["files"] += 1
        bucket["bytes"] += entry.bytes
        bucket["lines"] += entry.lines
        bucket["approx_tokens"] += entry.approx_tokens

    totals = {
        "files": len(entries),
        "bytes": sum(e.bytes for e in entries),
        "lines": sum(e.lines for e in entries),
        "approx_tokens": sum(e.approx_tokens for e in entries),
    }

    return {
        "root": root.name,
        "token_estimate_method": "ceil(utf8_chars / 4) heuristic",
        "totals": totals,
        "by_category": by_category,
        "files": [asdict(e) for e in entries],
    }


def format_markdown(report: dict[str, object], top: int | None = None) -> str:
    totals = report["totals"]
    by_cat = report["by_category"]
    files = report["files"]
    assert isinstance(totals, dict)
    assert isinstance(by_cat, dict)
    assert isinstance(files, list)

    lines: list[str] = [
        f"# Agent-Facing Text Inventory: `{report['root']}`",
        "",
        f"- Total files: **{totals['files']}** | Bytes: **{totals['bytes']:,}** | Lines: **{totals['lines']:,}** | Est. tokens (`chars/4`): **~{totals['approx_tokens']:,}**",
        "",
        "## By Category",
        "",
        "| Category | Files | Bytes | Lines | Est. Tokens |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for cat, stats in sorted(by_cat.items(), key=lambda kv: -kv[1]["bytes"]):
        lines.append(
            f"| `{cat}` | {stats['files']} | {stats['bytes']:,} | {stats['lines']:,} | ~{stats['approx_tokens']:,} |"
        )

    shown = files[:top] if top is not None and top > 0 else files
    heading = f"## Files (top {len(shown)} of {len(files)} by bytes)" if top and top < len(files) else f"## Files ({len(files)})"
    lines.extend(
        [
            "",
            heading,
            "",
            "| Path | Category | Bytes | Lines | Est. Tokens | Tracked |",
            "| --- | --- | ---: | ---: | ---: | --- |",
        ]
    )
    for item in shown:
        tracked = "yes" if item["tracked"] is True else ("no" if item["tracked"] is False else "n/a")
        lines.append(
            f"| `{item['path']}` | `{item['category']}` | {item['bytes']:,} | {item['lines']:,} | ~{item['approx_tokens']:,} | {tracked} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inventory unstructured agent-facing text files in a repository."
    )
    parser.add_argument("root", nargs="?", default=".", help="Repository root directory")
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Glob pattern (repo-relative POSIX path) to exclude; repeatable",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=None,
        help="Show only the top N largest files in markdown output",
    )
    args = parser.parse_args(argv)

    try:
        report = scan_repository(Path(args.root), excludes=args.exclude)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    else:
        sys.stdout.write(format_markdown(report, top=args.top))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
