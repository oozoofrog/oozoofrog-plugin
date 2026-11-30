#!/usr/bin/env python3
"""Read-only quota readiness check for hillclimb-orchestrator workers.

Inspects:
  - `orca account list --json` (Claude weekly, Claude Fable weekly, Codex weekly)
  - `~/.gemini/antigravity-cli/quota-mirror/accounts/*.json` (Antigravity Gemini/3p)

Never reads credentials, tokens, or Keychain secrets.
"""

from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
from datetime import datetime, timezone


def fmt_pct(val: float | None) -> str:
    if val is None:
        return "unknown"
    return f"{val:.1f}%"


def read_orca_limits() -> dict:
    cmd = os.environ.get("ORCA_CLI_COMMAND", "orca")
    try:
        proc = subprocess.run(
            [cmd, "account", "list", "--json"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return {}
        data = json.loads(proc.stdout)
        return data.get("result", {}).get("rateLimits", {}) or {}
    except Exception:
        return {}


def read_antigravity_mirror() -> list[dict]:
    pattern = os.path.expanduser(
        "~/.gemini/antigravity-cli/quota-mirror/accounts/*.json"
    )
    out: list[dict] = []
    now = datetime.now(timezone.utc)
    for path in sorted(glob.glob(pattern)):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            written_raw = data.get("written_at")
            stale = True
            age_min = None
            if isinstance(written_raw, str):
                dt = datetime.fromisoformat(written_raw.replace("Z", "+00:00"))
                age_min = int((now - dt).total_seconds() // 60)
                stale = age_min > 60
            quota = data.get("quota", {}) or {}

            def rem(key: str) -> float | None:
                entry = quota.get(key)
                if isinstance(entry, dict) and entry.get("remaining_fraction") is not None:
                    return float(entry["remaining_fraction"]) * 100.0
                return None

            out.append(
                {
                    "email": data.get("email", os.path.basename(path)),
                    "tier": data.get("plan_tier", "unknown"),
                    "stale": stale,
                    "age_min": age_min,
                    "gemini_5h": rem("gemini-5h"),
                    "gemini_weekly": rem("gemini-weekly"),
                    "third_party_weekly": rem("3p-weekly"),
                }
            )
        except Exception:
            continue
    return out


def remaining_from_window(window: dict | None) -> tuple[float | None, str]:
    if not isinstance(window, dict) or window.get("usedPercent") is None:
        return None, "-"
    rem = max(0.0, 100.0 - float(window["usedPercent"]))
    reset = window.get("resetDescription") or "-"
    return rem, str(reset)


def status_tag(rem: float | None, stale: bool = False) -> str:
    if stale:
        return "stale (>1h)"
    if rem is None:
        return "unknown"
    if rem <= 10.0:
        return "avoid (<=10%)"
    if rem <= 20.0:
        return "caution (<=20%, no fan-out)"
    return "ready"


def main() -> int:
    limits = read_orca_limits()
    ag_accounts = read_antigravity_mirror()

    codex = limits.get("codex") or {}
    codex_rem, codex_reset = remaining_from_window(codex.get("weekly"))

    claude = limits.get("claude") or {}
    claude_rem, claude_reset = remaining_from_window(claude.get("weekly"))
    fable_rem, fable_reset = remaining_from_window(claude.get("fableWeekly"))
    # Fable consumes both fableWeekly and general Claude weekly headroom.
    if fable_rem is not None and claude_rem is not None:
        fable_eff = min(fable_rem, claude_rem)
    else:
        fable_eff = fable_rem if fable_rem is not None else claude_rem

    rows = [
        (
            "Codex (gpt-6.2-astra)",
            fmt_pct(codex_rem),
            codex_reset,
            status_tag(codex_rem),
            codex_rem if codex_rem is not None else -1.0,
            "--agent codex --model gpt-6.2-astra --effort high",
        ),
        (
            "Claude Fable (claude-fable-5-2)",
            f"fable {fmt_pct(fable_rem)} / claude {fmt_pct(claude_rem)}",
            fable_reset if fable_reset != "-" else claude_reset,
            status_tag(fable_eff),
            fable_eff if fable_eff is not None else -1.0,
            "--agent claude --model claude-fable-5-2 --effort high",
        ),
    ]

    if ag_accounts:
        for acc in ag_accounts:
            eff = None
            if not acc["stale"] and acc["gemini_weekly"] is not None:
                eff = (
                    min(acc["gemini_weekly"], acc["gemini_5h"])
                    if acc["gemini_5h"] is not None
                    else acc["gemini_weekly"]
                )
            label = f"Antigravity ({acc['tier']})"
            rem_str = (
                f"5h {fmt_pct(acc['gemini_5h'])} / 7d {fmt_pct(acc['gemini_weekly'])} "
                f"(3p {fmt_pct(acc['third_party_weekly'])})"
            )
            reset_str = f"snapshot {acc['age_min']}m ago" if acc["age_min"] is not None else "-"
            rows.append(
                (
                    label,
                    rem_str,
                    reset_str,
                    status_tag(eff, stale=acc["stale"]),
                    eff if eff is not None else -1.0,
                    "--agent antigravity",
                )
            )
    else:
        rows.append(
            (
                "Antigravity",
                "unknown (no mirror file)",
                "-",
                "unknown",
                -1.0,
                "--agent antigravity",
            )
        )

    print("| Backend | Remaining | Reset / Snapshot | Readiness | Worker Flags |")
    print("|---|---|---|---|---|")
    for name, rem_str, reset_str, tag, _, flags in rows:
        print(f"| {name} | {rem_str} | {reset_str} | {tag} | `{flags}` |")

    usable = sorted(
        [r for r in rows if r[4] > 10.0],
        key=lambda r: r[4],
        reverse=True,
    )
    print()
    if usable:
        print(f"Recommended primary worker (Mode A Main / Mode B Implementer): {usable[0][0]} (`{usable[0][5]}`)")
        if len(usable) >= 2:
            print(f"Recommended cross-model pair (Mode A Moonshot / Mode B Reviewer): {usable[1][0]} (`{usable[1][5]}`)")
        else:
            print("Cross-model pairing note: only 1 backend currently has verified >10% live headroom.")
    else:
        print("No backend has verified >10% live headroom; check stale snapshots or wait for reset.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
