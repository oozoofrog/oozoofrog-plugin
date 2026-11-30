from __future__ import annotations

import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = SKILL_ROOT / "scripts" / "check-hillclimb-quota.py"


def load_script_module():
    spec = importlib.util.spec_from_file_location("check_hillclimb_quota", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CheckHillclimbQuotaTests(unittest.TestCase):
    def test_helpers_format_and_classify_thresholds(self) -> None:
        mod = load_script_module()
        self.assertEqual("unknown", mod.fmt_pct(None))
        self.assertEqual("42.5%", mod.fmt_pct(42.5))

        self.assertEqual((None, "-"), mod.remaining_from_window(None))
        self.assertEqual((None, "-"), mod.remaining_from_window({}))
        self.assertEqual((75.0, "in 2d"), mod.remaining_from_window({"usedPercent": 25, "resetDescription": "in 2d"}))
        self.assertEqual((0.0, "-"), mod.remaining_from_window({"usedPercent": 120}))

        self.assertEqual("stale (>1h)", mod.status_tag(90.0, stale=True))
        self.assertEqual("unknown", mod.status_tag(None))
        self.assertEqual("avoid (<=10%)", mod.status_tag(10.0))
        self.assertEqual("caution (<=20%, no fan-out)", mod.status_tag(20.0))
        self.assertEqual("ready", mod.status_tag(20.1))

    def test_graceful_when_orca_and_mirror_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                "PATH": os.environ.get("PATH", ""),
                "HOME": tmp,
                "ORCA_CLI_COMMAND": str(Path(tmp) / "missing-orca"),
            }
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT_PATH)],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc.returncode, proc.stderr)
            self.assertIn("| Backend | Remaining | Reset / Snapshot | Readiness | Worker Flags |", proc.stdout)
            self.assertIn("unknown (no mirror file)", proc.stdout)
            self.assertIn("No backend has verified >10% live headroom", proc.stdout)

    def test_ranks_live_backends_and_respects_fable_and_stale_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_orca = tmp_path / "fake-orca"
            orca_payload = {
                "result": {
                    "rateLimits": {
                        "codex": {
                            "weekly": {"usedPercent": 30, "resetDescription": "in 3d"},
                        },
                        "claude": {
                            "weekly": {"usedPercent": 85, "resetDescription": "in 1d"},
                            "fableWeekly": {"usedPercent": 10, "resetDescription": "in 4d"},
                        },
                    }
                }
            }
            fake_orca.write_text(
                f"#!/bin/sh\nprintf '%s\\n' '{json.dumps(orca_payload)}'\n",
                encoding="utf-8",
            )
            fake_orca.chmod(0o755)

            accounts_dir = tmp_path / ".gemini" / "antigravity-cli" / "quota-mirror" / "accounts"
            accounts_dir.mkdir(parents=True)
            now = datetime.now(timezone.utc)
            fresh = {
                "email": "user@example.invalid",
                "plan_tier": "pro",
                "written_at": (now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z"),
                "quota": {
                    "gemini-5h": {"remaining_fraction": 0.90},
                    "gemini-weekly": {"remaining_fraction": 0.85},
                    "3p-weekly": {"remaining_fraction": 0.05},
                },
            }
            stale = {
                "email": "old@example.invalid",
                "plan_tier": "legacy",
                "written_at": (now - timedelta(minutes=120)).isoformat().replace("+00:00", "Z"),
                "quota": {
                    "gemini-5h": {"remaining_fraction": 1.0},
                    "gemini-weekly": {"remaining_fraction": 1.0},
                },
            }
            (accounts_dir / "01-fresh.json").write_text(json.dumps(fresh), encoding="utf-8")
            (accounts_dir / "02-stale.json").write_text(json.dumps(stale), encoding="utf-8")
            (accounts_dir / "03-broken.json").write_text("{not-json", encoding="utf-8")

            env = {
                "PATH": os.environ.get("PATH", ""),
                "HOME": tmp,
                "ORCA_CLI_COMMAND": str(fake_orca),
            }
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT_PATH)],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc.returncode, proc.stderr)
            # Antigravity fresh (85%) > Codex (70%) > Fable effective min(90%, 15%) = 15% (caution).
            self.assertIn("Antigravity (pro)", proc.stdout)
            self.assertIn("stale (>1h)", proc.stdout)
            self.assertIn("caution (<=20%, no fan-out)", proc.stdout)
            self.assertIn("Recommended primary worker (Mode A Main / Mode B Implementer): Antigravity (pro)", proc.stdout)
            self.assertIn("Recommended cross-model pair (Mode A Moonshot / Mode B Reviewer): Codex (gpt-6.2-astra)", proc.stdout)
            # Email addresses from mirror files must not be printed.
            self.assertNotIn("user@example.invalid", proc.stdout)
            self.assertNotIn("old@example.invalid", proc.stdout)

    def test_script_is_executable(self) -> None:
        mode = SCRIPT_PATH.stat().st_mode
        self.assertTrue(bool(mode & stat.S_IXUSR), "check-hillclimb-quota.py must be executable")


if __name__ == "__main__":
    unittest.main()
