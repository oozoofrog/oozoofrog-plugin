#!/usr/bin/env python3
"""Compare the facts of two Markdown blog posts, such as a Korean and an English version.

Compared outside front matter and HTML comments:
- digit numbers in prose, as a set (commas removed, leading zeros dropped)
- numbers in each table row that has any, in order, row by row
- fenced code blocks, in order, after removing list and blockquote indentation
- inline code spans, as a set
- link targets and bare URLs, as a set, without #anchors
- the count of second-level headings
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
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^\s)]+)")
LINK_FULL = re.compile(r"!?\[([^\]\n]*)\]\(\s*(?:<[^>\n]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
LINK_DEFINITION = re.compile(r"(?m)^[ \t]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(<[^>\n]+>|\S+)[^\n]*$")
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
            blocks.append("\n".join(current).rstrip())
            fence = None
        else:
            current.append(strip_prefix(line, width).rstrip())
    if fence is not None:
        blocks.append("\n".join(current).rstrip())
    return blocks, "\n".join(prose)


def numbers_in(text: str) -> list[str]:
    return [re.sub(r"^0+(?=\d)", "", token.replace(",", "")) for token in NUMBER.findall(text)]


def drop_anchor(target: str) -> str:
    return target.split("#", 1)[0]


def facts(path: Path) -> dict[str, object]:
    text = split_front_matter(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    blocks, prose = split_code(text)
    prose = HTML_COMMENT.sub(" ", prose)
    no_inline = INLINE.sub(" ", prose)
    spans = {m.group(2).strip() for m in INLINE.finditer(prose)}
    targets = [d.strip("<>") for d in LINK.findall(no_inline) + LINK_DEFINITION.findall(no_inline)]
    targets += AUTOLINK.findall(no_inline) + [u.rstrip(".,;:!?") for u in BARE_URL.findall(no_inline)]
    links = {drop_anchor(t) for t in targets if drop_anchor(t)}
    plain = LINK_FULL.sub(r"\1", LINK_DEFINITION.sub(" ", LIST_MARKER.sub("", no_inline)))
    plain = FOOTNOTE_MARK.sub(" ", BARE_URL.sub(" ", plain))
    rows = []
    for line in no_inline.splitlines():
        row = line.strip()
        if row.startswith("|") and not TABLE_SEPARATOR.match(row):
            sequence = numbers_in(FOOTNOTE_MARK.sub(" ", BARE_URL.sub(" ", LINK_FULL.sub(r"\1", row))))
            if sequence:
                rows.append(sequence)
    headings = sum(1 for line in prose.splitlines() if re.match(r"^##\s+\S", line))
    return {"numbers": set(numbers_in(plain)), "rows": rows, "blocks": blocks, "spans": spans,
            "links": links, "headings": headings}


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
                problems.append(f"table row {index} numbers differ: {' '.join(x)} in {first.name}, {' '.join(y)} in {second.name}")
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
