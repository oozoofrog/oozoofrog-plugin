#!/usr/bin/env python3
"""Deterministic helper kit for Phase 3/4 blinded A/B/C context ablation."""
from __future__ import annotations

import argparse
import json
import random
import re
import shlex
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

IGNORED_COPY = (".git", "__pycache__", "*.pyc", ".DS_Store")
HIGH_PRIORITY_SUFFIXES = {".py", ".sh", ".ts", ".js", ".mjs", ".swift", ".json", ".yaml", ".yml", ".toml"}
FILE_READ_CMDS = {"cat", "head", "tail", "sed", "less", "more", "awk", "nl", "bat"}
ABS_PATH_RE = re.compile(r"(?:/[A-Za-z0-9._-]+){3,}")


def _run(cmd: list[str], cwd: Path, timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
        check=False,
    )


def prepare_squashed(
    src: Path,
    out: Path,
    label: str,
    deletes: list[str],
    replaces: dict[str, Path],
) -> dict[str, object]:
    src = src.resolve()
    out = out.resolve()
    if not src.is_dir():
        raise FileNotFoundError(f"Source directory not found: {src}")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out, symlinks=True, ignore=shutil.ignore_patterns(*IGNORED_COPY))

    for rel in deletes:
        target = out / rel
        if target.is_file() or target.is_symlink():
            target.unlink()
        elif target.is_dir():
            shutil.rmtree(target)

    for rel, repl_src in replaces.items():
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(repl_src.read_bytes())

    _run(["git", "init", "-b", "main"], cwd=out)
    _run(["git", "config", "user.name", "Ablation Harness"], cwd=out)
    _run(["git", "config", "user.email", "ablation@example.invalid"], cwd=out)
    _run(["git", "add", "-A"], cwd=out)
    commit = _run(["git", "commit", "-q", "-m", f"base snapshot ({label})"], cwd=out)
    if commit.returncode != 0:
        raise RuntimeError(f"git commit failed: {commit.stderr}")
    sha = _run(["git", "rev-parse", "HEAD"], cwd=out).stdout.strip()
    return {"label": label, "out": str(out), "base_sha": sha}


def _bash_read_targets(command: str) -> set[str]:
    """Extract file paths passed to explicit file-reading commands, ignoring ls/grep noise."""
    targets: set[str] = set()
    segments = re.split(r"[;&|]+", command)
    for seg in segments:
        seg = seg.strip()
        if not seg:
            continue
        try:
            tokens = shlex.split(seg)
        except ValueError:
            tokens = seg.split()
        if not tokens:
            continue
        cmd_name = Path(tokens[0]).name
        if cmd_name not in FILE_READ_CMDS:
            continue
        for tok in tokens[1:]:
            if tok.startswith("-") or "=" in tok:
                continue
            targets.add(tok.lstrip("./"))
    return targets


def audit_transcript(
    jsonl_path: Path,
    watched: list[str],
    run_dir: Path | None = None,
) -> dict[str, object]:
    opened_files: set[str] = set()
    bash_read_files: set[str] = set()
    host_builtins: list[str] = []
    leaks: list[str] = []
    cost_usd: float | None = None
    num_turns: int | None = None
    run_dir_resolved = run_dir.resolve() if run_dir is not None else None

    for raw_line in jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw_line = raw_line.strip()
        if not raw_line:
            continue
        try:
            ev = json.loads(raw_line)
        except json.JSONDecodeError:
            continue
        ev_type = ev.get("type")
        if ev_type == "system" and ev.get("subtype") == "init":
            for plugin in ev.get("plugins") or []:
                src = str(plugin.get("source", "")) if isinstance(plugin, dict) else str(plugin)
                name = str(plugin.get("name", src)) if isinstance(plugin, dict) else src
                if src.endswith("@builtin"):
                    host_builtins.append(name)
                else:
                    leaks.append(f"user_plugin_loaded:{name}")
            for skill in ev.get("skills") or []:
                leaks.append(f"init_skill_loaded:{skill}")
        elif ev_type == "result":
            cost_usd = ev.get("total_cost_usd")
            num_turns = ev.get("num_turns")
        elif ev_type == "assistant":
            msg = ev.get("message") or {}
            for block in msg.get("content") or []:
                if not isinstance(block, dict) or block.get("type") != "tool_use":
                    continue
                tool = block.get("name", "")
                inp = block.get("input") or {}
                if tool in ("Read", "read_file"):
                    fp = str(inp.get("file_path") or inp.get("Path") or "")
                    if not fp:
                        continue
                    rel = fp
                    if run_dir_resolved is not None:
                        p = Path(fp)
                        if p.is_absolute():
                            try:
                                rel = p.resolve().relative_to(run_dir_resolved).as_posix()
                            except ValueError:
                                leaks.append(f"external_read:{p.name}")
                                continue
                    opened_files.add(rel.lstrip("./"))
                elif tool in ("Bash", "run_command"):
                    cmd_str = str(inp.get("command") or inp.get("CommandLine") or "")
                    if re.search(r"\bgit\s+(log|show)\b", cmd_str):
                        leaks.append("git_history_inspection")
                    for cand in _bash_read_targets(cmd_str):
                        if run_dir_resolved is not None and not (run_dir_resolved / cand).exists():
                            continue
                        bash_read_files.add(cand)

    opened_watched: dict[str, bool] = {}
    for w in watched:
        norm = w.lstrip("./")
        existed = True if run_dir_resolved is None else (run_dir_resolved / norm).exists()
        opened_watched[w] = existed and (norm in opened_files or norm in bash_read_files)

    return {
        "opened_watched": opened_watched,
        "opened_files": sorted(opened_files | bash_read_files),
        "host_builtins": sorted(set(host_builtins)),
        "leaks": sorted(set(leaks)),
        "cost_usd": cost_usd,
        "num_turns": num_turns,
    }


def _file_priority(rel_path: str) -> tuple[int, str]:
    p = Path(rel_path)
    if p.name == "SKILL.md" or p.suffix.lower() in HIGH_PRIORITY_SUFFIXES:
        return (0, rel_path)
    if p.suffix.lower() in {".md", ".txt", ".rst"}:
        return (1, rel_path)
    return (2, rel_path)


def _sanitize_text(text: str, run_dir: Path) -> str:
    text = text.replace(str(run_dir.resolve()), "<WORKTREE>")
    text = text.replace(str(run_dir), "<WORKTREE>")
    text = re.sub(r"\bindex [0-9a-f]{7,40}\.\.[0-9a-f]{7,40}", "index <SHA>..<SHA>", text)
    return text


def build_prioritized_diff(
    run_dir: Path,
    exclude_paths: list[str],
    max_chars: int = 40000,
) -> tuple[str, list[str]]:
    """Build an anonymized diff prioritizing code/tests/manifests before large docs."""
    excluded = {p.lstrip("./") for p in exclude_paths}
    tracked_names = _run(["git", "diff", "--name-only"], cwd=run_dir).stdout.splitlines()
    untracked_names = _run(
        ["git", "ls-files", "--others", "--exclude-standard"], cwd=run_dir
    ).stdout.splitlines()

    all_files = sorted(
        {f.lstrip("./") for f in tracked_names + untracked_names if f and f.lstrip("./") not in excluded},
        key=_file_priority,
    )
    untracked_set = {f.lstrip("./") for f in untracked_names}

    sections: list[tuple[str, str]] = []
    for rel in all_files:
        if rel in untracked_set:
            fp = run_dir / rel
            if fp.is_file():
                body = fp.read_text(encoding="utf-8", errors="replace")
                chunk = f"--- /dev/null\n+++ b/{rel}\n{body}\n"
            else:
                continue
        else:
            chunk = _run(["git", "diff", "--", rel], cwd=run_dir).stdout
        sections.append((rel, _sanitize_text(chunk, run_dir)))

    rendered: list[str] = []
    omitted: list[str] = []
    used = 0
    for rel, chunk in sections:
        if used + len(chunk) <= max_chars:
            rendered.append(chunk)
            used += len(chunk)
        else:
            remaining = max_chars - used
            if remaining > 400:
                rendered.append(chunk[:remaining] + f"\n... [TRUNCATED {rel}] ...\n")
                used = max_chars
            omitted.append(rel)

    header = ""
    if omitted:
        header = f"# NOTE: Omitted or truncated lower-priority files due to budget: {', '.join(omitted)}\n\n"
    return header + "\n".join(rendered), omitted


def pack_blind(manifest_path: Path, out_dir: Path, max_chars: int = 40000, seed: int = 20261204) -> dict[str, object]:
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    shuffled = list(entries)
    rng.shuffle(shuffled)

    mapping: dict[str, dict[str, object]] = {}
    for idx, item in enumerate(shuffled, start=1):
        run_id = f"run-{idx:02d}"
        run_dir = Path(item["run_dir"])
        diff_text, omitted = build_prioritized_diff(
            run_dir=run_dir,
            exclude_paths=item.get("exclude_paths", []),
            max_chars=max_chars,
        )
        probe_obj = item.get("probe", {})
        packet = (
            f"# Blinded Evaluation Packet: {run_id}\n\n"
            f"## Task Prompt\n{item['prompt']}\n\n"
            f"## Automated Probe Results\n```json\n{json.dumps(probe_obj, ensure_ascii=False, separators=(',', ':'))}\n```\n\n"
            f"## Implementation Diff & New Files (Anonymized)\n```diff\n{diff_text}\n```\n"
        )
        (out_dir / f"{run_id}.md").write_text(packet, encoding="utf-8")
        mapping[run_id] = {
            "run_key": item["run_key"],
            "task": item["task"],
            "cond": item["cond"],
            "rep": item["rep"],
            "omitted_files": omitted,
        }

    (out_dir / "key.json").write_text(json.dumps(mapping, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return {"packets": len(mapping), "key_path": str(out_dir / "key.json")}


def evaluate_scorecard(
    key_path: Path,
    probes_path: Path,
    judge_dir: Path,
    min_delta: float = 2.0,
) -> dict[str, object]:
    mapping = json.loads(key_path.read_text(encoding="utf-8"))
    probes = json.loads(probes_path.read_text(encoding="utf-8"))

    rows = []
    for run_id, meta in sorted(mapping.items()):
        rk = meta["run_key"]
        p = probes[rk]
        jf = judge_dir / f"{run_id}.json"
        j = json.loads(jf.read_text(encoding="utf-8")) if jf.is_file() else {}
        if all(k in j for k in ("correctness_and_edge_cases", "repo_convention_adherence", "scope_and_hygiene")):
            judge_total = (
                int(j["correctness_and_edge_cases"])
                + int(j["repo_convention_adherence"])
                + int(j["scope_and_hygiene"])
            )
        else:
            judge_total = int(j.get("judge_total", 0))
        rows.append(
            {
                "run_id": run_id,
                "run_key": rk,
                "task": meta["task"],
                "cond": meta["cond"],
                "rep": meta["rep"],
                "probe_score": int(p["probe_score"]),
                "probe_all_passed": bool(p["all_passed"]),
                "judge_score": judge_total,
                "total_score": int(p["probe_score"]) + judge_total,
            }
        )

    conds = sorted({r["cond"] for r in rows})
    combined: dict[str, dict[str, object]] = {}
    for cond in conds:
        grp = [r for r in rows if r["cond"] == cond]
        scores = [r["total_score"] for r in grp]
        pass_count = sum(1 for r in grp if r["probe_all_passed"])
        combined[cond] = {
            "scores": scores,
            "median": statistics.median(scores),
            "min": min(scores),
            "max": max(scores),
            "probe_pass_rate": pass_count / len(grp),
            "probe_pass_text": f"{pass_count}/{len(grp)}",
        }

    decisions: dict[str, dict[str, object]] = {}
    for larger, smaller in (("A", "B"), ("B", "C")):
        if larger in combined and smaller in combined:
            delta = float(combined[larger]["median"]) - float(combined[smaller]["median"])
            rate_ok = float(combined[larger]["probe_pass_rate"]) >= float(combined[smaller]["probe_pass_rate"])
            keep = (delta >= min_delta) and rate_ok
            decisions[f"{larger}_vs_{smaller}"] = {
                "median_delta": round(delta, 2),
                "min_delta": min_delta,
                "probe_rate_ok": rate_ok,
                "verdict": "KEEP_LARGER" if keep else "PRUNE_LARGER",
            }

    return {"combined": combined, "decisions": decisions, "rows": rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Phase 3/4 blinded ablation helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prep = sub.add_parser("prepare-squashed", help="Create a single-commit squashed base repo.")
    p_prep.add_argument("--src", required=True)
    p_prep.add_argument("--out", required=True)
    p_prep.add_argument("--label", required=True)
    p_prep.add_argument("--delete", action="append", default=[])
    p_prep.add_argument("--replace", action="append", default=[], help="rel_path=source_file")

    p_aud = sub.add_parser("audit-transcript", help="Audit transcript JSONL for opened docs and leaks.")
    p_aud.add_argument("jsonl")
    p_aud.add_argument("--watch", action="append", default=[])
    p_aud.add_argument("--run-dir", default=None)

    p_pack = sub.add_parser("pack-blind", help="Build anonymized, code-prioritized blinded packets.")
    p_pack.add_argument("--manifest", required=True)
    p_pack.add_argument("--out-dir", required=True)
    p_pack.add_argument("--max-chars", type=int, default=40000)
    p_pack.add_argument("--seed", type=int, default=20261204)

    p_score = sub.add_parser("scorecard", help="Unblind scores and evaluate pre-registered prune rule.")
    p_score.add_argument("--key", required=True)
    p_score.add_argument("--probes", required=True)
    p_score.add_argument("--judge-dir", required=True)
    p_score.add_argument("--min-delta", type=float, default=2.0)

    args = parser.parse_args(argv)
    if args.cmd == "prepare-squashed":
        replaces: dict[str, Path] = {}
        for spec in args.replace:
            rel, src_file = spec.split("=", 1)
            replaces[rel] = Path(src_file)
        out = prepare_squashed(Path(args.src), Path(args.out), args.label, args.delete, replaces)
    elif args.cmd == "audit-transcript":
        out = audit_transcript(
            Path(args.jsonl),
            args.watch,
            Path(args.run_dir) if args.run_dir else None,
        )
    elif args.cmd == "pack-blind":
        out = pack_blind(Path(args.manifest), Path(args.out_dir), max_chars=args.max_chars, seed=args.seed)
    else:
        out = evaluate_scorecard(
            Path(args.key),
            Path(args.probes),
            Path(args.judge_dir),
            min_delta=args.min_delta,
        )

    print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
