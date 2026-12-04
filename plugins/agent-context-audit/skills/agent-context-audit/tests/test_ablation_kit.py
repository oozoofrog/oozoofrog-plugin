from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import ablation_kit  # noqa: E402


class AblationKitTests(unittest.TestCase):
    def test_audit_transcript_ignores_host_builtins_and_nonexistent_bash_mentions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "worktree"
            run_dir.mkdir()
            (run_dir / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
            # docs/CONTEXT.md intentionally does NOT exist (Condition C)

            events = [
                {
                    "type": "system",
                    "subtype": "init",
                    "plugins": [
                        {"name": "cc-plugin-agents-md", "source": "cc-plugin-agents-md@builtin"},
                    ],
                    "skills": [],
                },
                {
                    "type": "assistant",
                    "message": {
                        "content": [
                            {"type": "tool_use", "name": "Bash", "input": {"command": "ls docs/CONTEXT.md && git grep CONTEXT.md"}},
                            {"type": "tool_use", "name": "Read", "input": {"file_path": str(run_dir / "AGENTS.md")}},
                        ]
                    },
                },
                {"type": "result", "total_cost_usd": 0.12, "num_turns": 3},
            ]
            jsonl = root / "t.jsonl"
            jsonl.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

            report = ablation_kit.audit_transcript(
                jsonl,
                watched=["AGENTS.md", "docs/CONTEXT.md"],
                run_dir=run_dir,
            )
            self.assertEqual([], report["leaks"])
            self.assertEqual(["cc-plugin-agents-md"], report["host_builtins"])
            self.assertTrue(report["opened_watched"]["AGENTS.md"])
            self.assertFalse(report["opened_watched"]["docs/CONTEXT.md"])

    def test_audit_transcript_flags_user_plugin_and_git_history_leaks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jsonl = Path(tmp) / "leak.jsonl"
            events = [
                {
                    "type": "system",
                    "subtype": "init",
                    "plugins": [{"name": "custom-helper", "source": "custom-helper@local"}],
                    "skills": ["my-skill"],
                },
                {
                    "type": "assistant",
                    "message": {
                        "content": [
                            {"type": "tool_use", "name": "Bash", "input": {"command": "git log -n 5 AGENTS.md"}},
                        ]
                    },
                },
            ]
            jsonl.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
            report = ablation_kit.audit_transcript(jsonl, watched=["AGENTS.md"])
            self.assertIn("user_plugin_loaded:custom-helper", report["leaks"])
            self.assertIn("init_skill_loaded:my-skill", report["leaks"])
            self.assertIn("git_history_inspection", report["leaks"])

    def test_prioritized_diff_keeps_code_before_bulky_docs_under_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
            (src / "README.md").write_text("intro\n", encoding="utf-8")

            base = root / "base"
            ablation_kit.prepare_squashed(src, base, label="C", deletes=[], replaces={})

            # Add a bulky doc edit AND a new Python script
            (base / "README.md").write_text("x" * 2000 + "\n", encoding="utf-8")
            (base / "scripts").mkdir()
            (base / "scripts" / "tool.py").write_text("def check():\n    return 42\n", encoding="utf-8")

            diff_text, omitted = ablation_kit.build_prioritized_diff(
                base, exclude_paths=["AGENTS.md"], max_chars=900
            )
            self.assertIn("def check():", diff_text)
            self.assertIn("README.md", omitted)
            self.assertNotIn("scripts/tool.py", omitted)

    def test_scorecard_applies_pre_registered_prune_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            key = {
                "run-01": {"run_key": "T1_A_r1", "task": "T1", "cond": "A", "rep": 1},
                "run-02": {"run_key": "T1_B_r1", "task": "T1", "cond": "B", "rep": 1},
                "run-03": {"run_key": "T1_C_r1", "task": "T1", "cond": "C", "rep": 1},
            }
            probes = {
                "T1_A_r1": {"probe_score": 12, "all_passed": True},
                "T1_B_r1": {"probe_score": 12, "all_passed": True},
                "T1_C_r1": {"probe_score": 10, "all_passed": False},
            }
            key_path = root / "key.json"
            probes_path = root / "probes.json"
            judge_dir = root / "judge"
            judge_dir.mkdir()
            key_path.write_text(json.dumps(key), encoding="utf-8")
            probes_path.write_text(json.dumps(probes), encoding="utf-8")
            # A=18, B=18, C=15 -> A vs B delta 0 (PRUNE_LARGER), B vs C delta +3 & better probe rate (KEEP_LARGER)
            for rid, score in (("run-01", 6), ("run-02", 6), ("run-03", 5)):
                (judge_dir / f"{rid}.json").write_text(
                    json.dumps({"run_id": rid, "judge_total": score}), encoding="utf-8"
                )

            result = ablation_kit.evaluate_scorecard(key_path, probes_path, judge_dir, min_delta=2.0)
            self.assertEqual("PRUNE_LARGER", result["decisions"]["A_vs_B"]["verdict"])
            self.assertEqual("KEEP_LARGER", result["decisions"]["B_vs_C"]["verdict"])

    def test_cli_outputs_compact_single_line_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jsonl = Path(tmp) / "empty.jsonl"
            jsonl.write_text("", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(SKILL_ROOT / "scripts/ablation_kit.py"), "audit-transcript", str(jsonl)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc.returncode, proc.stderr)
            self.assertEqual(1, len(proc.stdout.strip().splitlines()))


if __name__ == "__main__":
    unittest.main()
