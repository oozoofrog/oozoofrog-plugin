#!/usr/bin/env python3
"""Scan skills, references, code, and optional live MCP servers for LLM token waste.

Standard-library only. Emits deterministic reports and supports before/after snapshot diffs.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", ".build", ".swiftpm", "node_modules", "__pycache__", "dist",
    "build", ".venv", "venv", ".worktrees", "DerivedData",
}
CODE_SUFFIXES = {".swift", ".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs"}
TEST_DIR_HINTS = {"test", "tests", "fixtures", "evals", "examples", "__tests__"}
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")

THRESHOLDS = {
    "skill_warn_chars": 4500,
    "skill_high_chars": 8000,
    "ref_warn_chars": 12000,
    "ref_high_chars": 20000,
    "bundle_warn_chars": 16000,
    "mcp_total_warn_chars": 12000,
    "mcp_tool_warn_chars": 1800,
}

SMELL_PATTERNS: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "pretty_json",
        "medium",
        re.compile(r"\.prettyPrinted\b|json\.dumps\([^)]*indent\s*=|JSON\.stringify\([^)]*,\s*\d+\s*\)"),
        "Pretty-printed JSON adds whitespace tokens; consider compact JSON for agent-consumed CLI/tool output.",
    ),
    (
        "duplicate_structured_text",
        "high",
        re.compile(r"structuredContent"),
        "Verify content[].text does not duplicate the full JSON already carried in structuredContent.",
    ),
    (
        "png_or_retina_capture",
        "medium",
        re.compile(r"captureScreenshot|image/png|CGImageDestinationCreateWithData.*png", re.IGNORECASE),
        "Verify screenshots use JPEG and 1x CSS/point pixels when coordinates are logical (avoids 4x Retina vision tokens).",
    ),
]


VERSION = "0.2.0"  # keep equal to the Plugin manifests
PROBE_EXIT_GRACE = 3.0  # seconds to wait for the probed server at each stop step
STDERR_KEEP = 8192  # bytes of server stderr kept for the error message


def estimate_tokens(text: str) -> int:
    """Deterministic offline token estimate (ASCII ~4 chars/tok, non-ASCII ~1.5 chars/tok)."""
    if not text:
        return 0
    ascii_chars = sum(1 for ch in text if ord(ch) < 128)
    non_ascii = len(text) - ascii_chars
    return math.ceil(ascii_chars / 4.0 + non_ascii / 1.5)


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def is_test_path(rel: Path) -> bool:
    return any(part.lower() in TEST_DIR_HINTS for part in rel.parts) or rel.name.startswith("test_")


def check_local_links(md_path: Path, text: str) -> list[str]:
    broken: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            target = match.group(1).strip()
            if not target or "://" in target or target.startswith(("mailto:", "#")):
                continue
            resolved = (md_path.parent / target).resolve()
            if not resolved.exists():
                broken.append(target)
    return broken


def scan_skills(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    skills: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for skill_md in sorted(p for p in iter_files(root) if p.name == "SKILL.md"):
        skill_dir = skill_md.parent
        rel_dir = skill_dir.relative_to(root).as_posix()
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        skill_chars = len(text)
        skill_tokens = estimate_tokens(text)

        refs: list[dict[str, Any]] = []
        refs_dir = skill_dir / "references"
        if refs_dir.is_dir():
            for ref_md in sorted(refs_dir.rglob("*.md")):
                if any(part in SKIP_DIRS for part in ref_md.parts):
                    continue
                rtext = ref_md.read_text(encoding="utf-8", errors="replace")
                rchars = len(rtext)
                rtokens = estimate_tokens(rtext)
                rel_ref = ref_md.relative_to(skill_dir).as_posix()
                refs.append({"path": rel_ref, "chars": rchars, "est_tokens": rtokens})
                if rchars > THRESHOLDS["ref_high_chars"]:
                    findings.append({
                        "severity": "high",
                        "kind": "monolithic_reference",
                        "path": (skill_dir / rel_ref).relative_to(root).as_posix(),
                        "chars": rchars,
                        "est_tokens": rtokens,
                        "message": f"Monolithic reference ({rchars} chars); split by tool/workflow so single tasks load only one file.",
                    })
                elif rchars > THRESHOLDS["ref_warn_chars"]:
                    findings.append({
                        "severity": "medium",
                        "kind": "large_reference",
                        "path": (skill_dir / rel_ref).relative_to(root).as_posix(),
                        "chars": rchars,
                        "est_tokens": rtokens,
                        "message": f"Large reference ({rchars} chars); check whether distinct workflows can be split.",
                    })
                for broken in check_local_links(ref_md, rtext):
                    findings.append({
                        "severity": "high",
                        "kind": "broken_link",
                        "path": (skill_dir / rel_ref).relative_to(root).as_posix(),
                        "message": f"Broken local markdown link: {broken}",
                    })

        for broken in check_local_links(skill_md, text):
            findings.append({
                "severity": "high",
                "kind": "broken_link",
                "path": skill_md.relative_to(root).as_posix(),
                "message": f"Broken local markdown link: {broken}",
            })

        max_ref_chars = max((r["chars"] for r in refs), default=0)
        max_ref_tokens = max((r["est_tokens"] for r in refs), default=0)
        bundle_chars = skill_chars + max_ref_chars
        bundle_tokens = skill_tokens + max_ref_tokens

        if skill_chars > THRESHOLDS["skill_high_chars"]:
            findings.append({
                "severity": "high",
                "kind": "bloated_skill",
                "path": skill_md.relative_to(root).as_posix(),
                "chars": skill_chars,
                "est_tokens": skill_tokens,
                "message": f"SKILL.md is {skill_chars} chars (~{skill_tokens} est tokens); keep top-level instructions lean and move details into references/.",
            })
        elif skill_chars > THRESHOLDS["skill_warn_chars"]:
            findings.append({
                "severity": "medium",
                "kind": "large_skill",
                "path": skill_md.relative_to(root).as_posix(),
                "chars": skill_chars,
                "est_tokens": skill_tokens,
                "message": f"SKILL.md is {skill_chars} chars (~{skill_tokens} est tokens); consider trimming or routing long sections to references/.",
            })

        if bundle_chars > THRESHOLDS["bundle_warn_chars"]:
            findings.append({
                "severity": "medium",
                "kind": "heavy_task_bundle",
                "path": rel_dir,
                "chars": bundle_chars,
                "est_tokens": bundle_tokens,
                "message": f"Worst single-task doc bundle (SKILL.md + largest ref) is {bundle_chars} chars (~{bundle_tokens} est tokens).",
            })

        skills.append({
            "skill": rel_dir,
            "skill_chars": skill_chars,
            "skill_est_tokens": skill_tokens,
            "ref_count": len(refs),
            "refs_total_chars": sum(r["chars"] for r in refs),
            "refs_total_est_tokens": sum(r["est_tokens"] for r in refs),
            "max_bundle_chars": bundle_chars,
            "max_bundle_est_tokens": bundle_tokens,
            "refs": refs,
        })
    return skills, findings


def scan_code_smells(root: Path) -> list[dict[str, Any]]:
    smells: list[dict[str, Any]] = []
    self_path = Path(__file__).resolve()
    for path in iter_files(root):
        if path.suffix not in CODE_SUFFIXES or path.resolve() == self_path:
            continue
        rel = path.relative_to(root)
        if is_test_path(rel):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        for kind, severity, pattern, advice in SMELL_PATTERNS:
            hits = [idx + 1 for idx, line in enumerate(lines) if pattern.search(line)]
            if hits:
                smells.append({
                    "severity": severity,
                    "kind": kind,
                    "path": rel.as_posix(),
                    "lines": hits[:10],
                    "hit_count": len(hits),
                    "message": advice,
                })
    return smells


def _stop_server(proc: subprocess.Popen, err_fd: int, err: bytearray, open_fds: list[int]) -> None:
    """Stop the probed server without an unbounded wait.

    stdin is closed first (EOF asks a well-behaved server to exit). Each wait has a
    timeout, and the pipes are closed instead of read to EOF, so a grandchild that
    inherited them cannot keep the probe waiting.
    """
    import os
    import select

    try:
        proc.stdin.close()
    except OSError:
        pass
    try:
        proc.wait(timeout=PROBE_EXIT_GRACE)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.wait(timeout=PROBE_EXIT_GRACE)
        except subprocess.TimeoutExpired:
            pass
    # Keep stderr that is already written, for the error message only.
    for _ in range(64):
        if err_fd not in open_fds or not select.select([err_fd], [], [], 0)[0]:
            break
        chunk = os.read(err_fd, 65536)
        if not chunk:
            break
        err.extend(chunk)
        del err[:-STDERR_KEEP]
    for stream in (proc.stdout, proc.stderr):
        try:
            stream.close()
        except OSError:
            pass


def probe_mcp_tools(command: str, timeout: float = 15.0) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    import os
    import select
    import time

    argv = shlex.split(command)
    proc = subprocess.Popen(
        argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0
    )
    assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None
    init_req = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "agent-context-audit", "version": VERSION}},
    })
    list_req = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tools_list = None
    buf = bytearray()
    err = bytearray()
    out_fd, err_fd = proc.stdout.fileno(), proc.stderr.fileno()
    # stderr is read in the same loop: a server that logs more than the pipe holds
    # would otherwise block before it answers.
    open_fds = [out_fd, err_fd]
    deadline = time.monotonic() + timeout
    try:
        proc.stdin.write((init_req + "\n" + list_req + "\n").encode("utf-8"))
        proc.stdin.flush()
        while tools_list is None and out_fd in open_fds:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            ready, _, _ = select.select(open_fds, [], [], remaining)
            if not ready:
                break
            for ready_fd in ready:
                chunk = os.read(ready_fd, 65536)
                if not chunk:
                    open_fds.remove(ready_fd)
                    continue
                if ready_fd == err_fd:
                    err.extend(chunk)
                    del err[:-STDERR_KEEP]
                    continue
                buf.extend(chunk)
                while b"\n" in buf and tools_list is None:
                    raw_line, _, rest = buf.partition(b"\n")
                    buf = bytearray(rest)
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    try:
                        msg = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if msg.get("id") == 2 and isinstance(msg.get("result"), dict) and isinstance(msg["result"].get("tools"), list):
                        tools_list = msg["result"]["tools"]
    except BrokenPipeError:
        pass  # The server exited before reading the requests; reported below.
    finally:
        _stop_server(proc, err_fd, err, open_fds)
    stderr_bytes = bytes(err)

    if tools_list is None:
        stderr = stderr_bytes.decode("utf-8", errors="replace").strip()[:240]
        raise RuntimeError(f"MCP server did not return tools/list within {timeout}s (stderr: {stderr})")

    compact = json.dumps(tools_list, ensure_ascii=False, separators=(",", ":"))
    total_chars = len(compact)
    total_tokens = estimate_tokens(compact)
    per_tool: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for tool in tools_list:
        tcompact = json.dumps(tool, ensure_ascii=False, separators=(",", ":"))
        tchars = len(tcompact)
        ttokens = estimate_tokens(tcompact)
        name = str(tool.get("name", "<unnamed>"))
        per_tool.append({"name": name, "chars": tchars, "est_tokens": ttokens})
        if tchars > THRESHOLDS["mcp_tool_warn_chars"]:
            findings.append({
                "severity": "medium",
                "kind": "bloated_mcp_tool",
                "path": f"mcp:{name}",
                "chars": tchars,
                "est_tokens": ttokens,
                "message": f"MCP tool '{name}' schema is {tchars} chars (~{ttokens} est tokens); tighten descriptions while keeping enums/bounds/safety.",
            })
    if total_chars > THRESHOLDS["mcp_total_warn_chars"]:
        findings.append({
            "severity": "high",
            "kind": "bloated_mcp_tools_list",
            "path": "mcp:tools/list",
            "chars": total_chars,
            "est_tokens": total_tokens,
            "message": f"Total MCP tools/list is {total_chars} chars (~{total_tokens} est tokens) across {len(tools_list)} tools.",
        })
    per_tool.sort(key=lambda item: item["chars"], reverse=True)
    return {
        "tool_count": len(tools_list),
        "total_chars": total_chars,
        "total_est_tokens": total_tokens,
        "tools": per_tool,
    }, findings


def build_report(root: Path, mcp_cmd: str | None = None, mcp_timeout: float = 15.0) -> dict[str, Any]:
    skills, doc_findings = scan_skills(root)
    code_smells = scan_code_smells(root)
    findings = list(doc_findings) + list(code_smells)
    mcp_data: dict[str, Any] | None = None
    if mcp_cmd:
        mcp_data, mcp_findings = probe_mcp_tools(mcp_cmd, timeout=mcp_timeout)
        findings.extend(mcp_findings)

    severity_rank = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: (severity_rank.get(f["severity"], 9), -(f.get("chars", 0)), f["path"]))
    total_skill_chars = sum(s["skill_chars"] for s in skills)
    total_ref_chars = sum(s["refs_total_chars"] for s in skills)
    total_doc_est_tokens = sum(s["skill_est_tokens"] + s["refs_total_est_tokens"] for s in skills)
    return {
        "target": root.name,
        "summary": {
            "skill_count": len(skills),
            "total_skill_chars": total_skill_chars,
            "total_ref_chars": total_ref_chars,
            "total_doc_chars": total_skill_chars + total_ref_chars,
            "total_doc_est_tokens": total_doc_est_tokens,
            "high_findings": sum(1 for f in findings if f["severity"] == "high"),
            "medium_findings": sum(1 for f in findings if f["severity"] == "medium"),
        },
        "mcp": mcp_data,
        "skills": sorted(skills, key=lambda s: s["max_bundle_chars"], reverse=True),
        "findings": findings,
    }


def format_comparison(before: dict[str, Any], after: dict[str, Any]) -> str:
    lines = ["=== Token Audit Before vs After ==="]
    def row(label: str, b: int, a: int) -> str:
        pct = ((a - b) / b * 100.0) if b else 0.0
        return f"  {label:32s}: {b:7d} -> {a:7d} ({pct:+6.1f}%)"

    bs, as_ = before["summary"], after["summary"]
    lines.append(row("Total doc chars", bs["total_doc_chars"], as_["total_doc_chars"]))
    lines.append(row("Total doc est tokens", bs["total_doc_est_tokens"], as_["total_doc_est_tokens"]))
    lines.append(row("High findings", bs["high_findings"], as_["high_findings"]))
    lines.append(row("Medium findings", bs["medium_findings"], as_["medium_findings"]))

    if before.get("mcp") and after.get("mcp"):
        lines.append(row("MCP tools/list chars", before["mcp"]["total_chars"], after["mcp"]["total_chars"]))
        lines.append(row("MCP tools/list est tokens", before["mcp"]["total_est_tokens"], after["mcp"]["total_est_tokens"]))

    before_skills = {s["skill"]: s for s in before.get("skills", [])}
    after_skills = {s["skill"]: s for s in after.get("skills", [])}
    changed: list[tuple[int, str]] = []
    for name in sorted(set(before_skills) | set(after_skills)):
        b_tok = before_skills.get(name, {}).get("max_bundle_est_tokens", 0)
        a_tok = after_skills.get(name, {}).get("max_bundle_est_tokens", 0)
        if b_tok != a_tok:
            changed.append((a_tok - b_tok, row(f"bundle {name}", b_tok, a_tok)))
    if changed:
        lines.append("Changed per-skill worst bundle (est tokens):")
        for _, text in sorted(changed, key=lambda item: item[0]):
            lines.append(text)
    return "\n".join(lines)


def format_human(report: dict[str, Any], top_n: int = 12) -> str:
    s = report["summary"]
    lines = [
        f"Token Audit Report — {report['target']}",
        f"Skills: {s['skill_count']} | SKILL.md: {s['total_skill_chars']} chars | references/: {s['total_ref_chars']} chars (~{s['total_doc_est_tokens']} est tokens)",
        f"Findings: {s['high_findings']} high, {s['medium_findings']} medium",
    ]
    if report.get("mcp"):
        m = report["mcp"]
        lines.append(f"MCP tools/list: {m['tool_count']} tools, {m['total_chars']} chars (~{m['total_est_tokens']} est tokens)")
    if report["skills"]:
        lines.append("\nTop skills by worst single-task bundle (SKILL.md + largest ref):")
        for item in report["skills"][:top_n]:
            lines.append(
                f"  - {item['skill']}: SKILL={item['skill_chars']}c, refs={item['ref_count']} ({item['refs_total_chars']}c), "
                f"max_bundle={item['max_bundle_chars']}c (~{item['max_bundle_est_tokens']} tok)"
            )
    if report["findings"]:
        lines.append("\nRanked Findings:")
        for f in report["findings"][:25]:
            loc = f["path"] + (f":{','.join(map(str, f['lines'][:4]))}" if f.get("lines") else "")
            lines.append(f"  [{f['severity'].upper():6s}] {f['kind']} — {loc}: {f['message']}")
    else:
        lines.append("\nNo token-budget findings.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Diagnose and compare LLM token budgets across skills, code, and MCP tools.")
    parser.add_argument("target", nargs="?", default=".", help="Directory to scan (default: current directory)")
    parser.add_argument("--mcp-cmd", help="Optional stdio command to probe live MCP tools/list")
    parser.add_argument("--mcp-timeout", type=float, default=15.0, help="Seconds to wait for MCP probe (default: 15)")
    parser.add_argument("--out", type=Path, help="Write full JSON report snapshot to this path")
    parser.add_argument("--compare", type=Path, help="Compare current scan against a saved baseline JSON snapshot")
    parser.add_argument("--json", action="store_true", help="Print full JSON report to stdout")
    parser.add_argument("--top", type=int, default=12, help="Number of top skills to show in text summary")
    args = parser.parse_args(argv)

    root = Path(args.target).resolve()
    if not root.is_dir():
        print(f"error: target directory does not exist: {root}", file=sys.stderr)
        return 2

    report = build_report(root, mcp_cmd=args.mcp_cmd, mcp_timeout=args.mcp_timeout)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_human(report, top_n=args.top))
        if args.compare:
            baseline = json.loads(args.compare.read_text(encoding="utf-8"))
            print("\n" + format_comparison(baseline, report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
