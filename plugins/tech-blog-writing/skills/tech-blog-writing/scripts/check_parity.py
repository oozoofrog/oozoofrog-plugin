#!/usr/bin/env python3
"""Compare the facts of two Markdown blog posts, such as a Korean and an English version.

Compared outside front matter and HTML comments:
- digit numbers in prose, as a set (commas removed, leading zeros dropped)
- numbers in each cell of each table row that has any, row by row (inline code included)
- fenced code blocks, character for character, after removing list and blockquote indentation
- inline code spans, as a set
- link targets, as a set, without #anchors: inline links, the reference links the text
  uses (resolved through their definitions), autolinks and bare URLs
- the count of second-level headings (up to 3 spaces of indentation)
Not compared: number words, units, signs, claim strength, section order, wording.
Exit code: 0 no difference, 1 differences printed, 2 a file could not be read.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

FENCE_OPEN = re.compile(r"^([ \t>]*)(`{3,}|~{3,})")
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)*|\d+(?:\.\d+)*")
INLINE = re.compile(r"(`+)(.+?)\1")
DEST = r"(<[^>\n]+>|(?:[^\s()]|\([^\s()]*\))+)"  # one level of balanced parentheses
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*" + DEST)
LINK_FULL = re.compile(r"!?\[([^\]\n]*)\]\(\s*" + DEST + r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
LINK_DEFINITION = re.compile(r"(?m)^[ \t]{0,3}\[(?!\^)([^\]\n]+)\]:[ \t]*(<[^>\n]+>|\S+)[^\n]*$")
REF_FULL = re.compile(r"!?\[([^\]\n]*)\]\[([^\]\n]*)\]")
REF_SHORTCUT = re.compile(r"(?<![\]!\\])\[([^\]\n^][^\]\n]*)\](?![\[(:])")
CELL_SPLIT = re.compile(r"(?<!\\)\|")
HEADING2 = re.compile(r"^ {0,3}##[ \t]+\S")
AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
BARE_URL = re.compile(r"https?://[^\s<>)\]]+")
FOOTNOTE_MARK = re.compile(r"\[\^[^\]\n]+\]")
LIST_MARKER = re.compile(r"(?m)^[ \t>]*(?:\d+[.)]|[-*+])[ \t]+")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
TABLE_SEPARATOR = re.compile(r"^\|?[\s:|-]+\|?$")


def split_front_matter(text: str) -> str:
    text = text.lstrip("﻿")
    for marker in ("---", "+++"):
        if text.startswith(marker + "\n"):
            end = text.find("\n" + marker, len(marker) + 1)
            if end != -1:
                return text[end + len(marker) + 1:].lstrip("\n")
    return text


def strip_prefix(line: str, width: int) -> str:
    i = 0
    while i < len(line) and i < width and line[i] in " \t>":
        i += 1
    return line[i:]


def split_code(text: str) -> tuple[list[str], str]:
    """Return fenced blocks (in order) and the prose with fenced blocks removed."""
    blocks: list[str] = []
    prose: list[str] = []
    fence: str | None = None
    width = 0
    current: list[str] = []
    for line in text.splitlines():
        opening = FENCE_OPEN.match(line)
        if fence is None:
            if opening and not (opening.group(2)[0] == "`" and "`" in line[opening.end():]):
                fence, width, current = opening.group(2), len(opening.group(1)), []
            else:
                prose.append(line)
            continue
        bare = strip_prefix(line, len(line)).strip()
        if bare and set(bare) == {fence[0]} and len(bare) >= len(fence):
            blocks.append("\n".join(current))
            fence = None
        else:
            current.append(strip_prefix(line, width))
    if fence is not None:
        blocks.append("\n".join(current))
    return blocks, "\n".join(prose)


def numbers_in(text: str) -> list[str]:
    return [re.sub(r"^0+(?=\d)", "", token.replace(",", "")) for token in NUMBER.findall(text)]


def drop_anchor(target: str) -> str:
    return target.split("#", 1)[0]


def label_key(label: str) -> str:
    return " ".join(label.lower().split())


def reference_targets(text: str) -> list[str]:
    """Targets of the reference links that the text uses, resolved through their definitions."""
    definitions = {label_key(m.group(1)): m.group(2).strip("<>") for m in LINK_DEFINITION.finditer(text)}
    body = LINK_DEFINITION.sub(" ", text)
    used = []
    for m in REF_FULL.finditer(body):
        used.append(label_key(m.group(2) or m.group(1)))
    for m in REF_SHORTCUT.finditer(REF_FULL.sub(" ", LINK_FULL.sub(" ", body))):
        if label_key(m.group(1)) in definitions:
            used.append(label_key(m.group(1)))
    return [definitions[key] for key in used if key in definitions]


def visible_text(text: str) -> str:
    """Link and reference syntax replaced by the text a reader sees."""
    text = REF_FULL.sub(r"\1", LINK_FULL.sub(r"\1", LINK_DEFINITION.sub(" ", text)))
    return FOOTNOTE_MARK.sub(" ", BARE_URL.sub(" ", text))


def table_rows(prose: str) -> list[tuple[tuple[str, ...], ...]]:
    """Numbers per cell, for each table row that has any. Inline code counts as cell text."""
    rows = []
    for line in prose.splitlines():
        row = line.strip()
        if not row.startswith("|") or TABLE_SEPARATOR.match(row):
            continue
        cells = CELL_SPLIT.split(row.strip("|"))
        numbers = tuple(tuple(numbers_in(visible_text(cell.replace("`", " ")))) for cell in cells)
        if any(numbers):
            rows.append(numbers)
    return rows


def facts(path: Path) -> dict[str, object]:
    text = split_front_matter(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    blocks, prose = split_code(text)
    prose = HTML_COMMENT.sub(" ", prose)
    no_inline = INLINE.sub(" ", prose)
    spans = {m.group(2).strip() for m in INLINE.finditer(prose)}
    no_definitions = LINK_DEFINITION.sub(" ", no_inline)
    targets = [d.strip("<>") for d in LINK.findall(no_definitions)] + reference_targets(no_inline)
    targets += AUTOLINK.findall(no_definitions) + [u.rstrip(".,;:!?") for u in BARE_URL.findall(no_definitions)]
    links = {drop_anchor(t) for t in targets if drop_anchor(t)}
    plain = visible_text(LIST_MARKER.sub("", no_inline))
    headings = sum(1 for line in prose.splitlines() if HEADING2.match(line))
    return {"numbers": set(numbers_in(plain)), "rows": table_rows(prose), "blocks": blocks, "spans": spans,
            "links": links, "headings": headings}


def show_row(row: tuple[tuple[str, ...], ...]) -> str:
    return "| " + " | ".join(" ".join(cell) or "-" for cell in row) + " |"


def compare(first: Path, second: Path) -> list[str]:
    a, b = facts(first), facts(second)
    problems: list[str] = []
    for label, key in (("number", "numbers"), ("inline code", "spans"), ("link", "links")):
        only_a, only_b = sorted(a[key] - b[key]), sorted(b[key] - a[key])
        if only_a:
            problems.append(f"{label} only in {first.name}: {', '.join(only_a)}")
        if only_b:
            problems.append(f"{label} only in {second.name}: {', '.join(only_b)}")
    if len(a["rows"]) != len(b["rows"]):
        problems.append(f"table rows with numbers differ in count: {len(a['rows'])} in {first.name}, {len(b['rows'])} in {second.name}")
    else:
        for index, (x, y) in enumerate(zip(a["rows"], b["rows"]), 1):
            if x != y:
                problems.append(f"table row {index} numbers differ: {show_row(x)} in {first.name}, {show_row(y)} in {second.name}")
    if len(a["blocks"]) != len(b["blocks"]):
        problems.append(f"code block count differs: {len(a['blocks'])} in {first.name}, {len(b['blocks'])} in {second.name}")
    for index, (x, y) in enumerate(zip(a["blocks"], b["blocks"]), 1):
        if x != y:
            problems.append(f"code block {index} differs")
    if a["headings"] != b["headings"]:
        problems.append(f"second-level heading count differs: {a['headings']} in {first.name}, {b['headings']} in {second.name}")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: check_parity.py <first.md> <second.md>", file=sys.stderr)
        return 2
    first, second = Path(argv[1]), Path(argv[2])
    try:
        problems = compare(first, second)
    except (OSError, UnicodeDecodeError) as error:
        print(f"cannot read: {error}", file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    if not problems:
        print("no difference in numbers, table rows, code, links or heading count")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
