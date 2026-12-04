from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = SKILL_ROOT / "scripts" / "inventory.py"

sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import inventory  # noqa: E402


class InventoryTests(unittest.TestCase):
    def test_classify_path_covers_claude_gemini_cursor_and_docs(self) -> None:
        self.assertEqual("root_instructions", inventory.classify_path("AGENTS.md"))
        self.assertEqual("root_instructions", inventory.classify_path("CLAUDE.md"))
        self.assertEqual("root_instructions", inventory.classify_path("GEMINI.md"))
        self.assertEqual("root_instructions", inventory.classify_path("sub/AGENTS.md"))
        self.assertEqual("root_instructions", inventory.classify_path("scripts/CONTEXT.md"))
        self.assertEqual("agent_rules", inventory.classify_path(".cursor/rules/style.mdc"))
        self.assertEqual("agent_rules", inventory.classify_path(".claude/rules/safety.md"))
        self.assertEqual("agent_rules", inventory.classify_path(".gemini/rules/format.md"))
        self.assertEqual("agent_rules", inventory.classify_path(".github/copilot-instructions.md"))
        self.assertEqual("skill_entry", inventory.classify_path("plugins/demo/skills/demo/SKILL.md"))
        self.assertEqual(
            "skill_reference",
            inventory.classify_path("plugins/demo/skills/demo/references/guide.md"),
        )
        self.assertEqual("architecture_spec", inventory.classify_path("docs/architecture.md"))
        self.assertEqual("architecture_spec", inventory.classify_path("README.md"))
        self.assertIsNone(inventory.classify_path("src/app.py"))
        self.assertIsNone(inventory.classify_path("plugins/demo/skills/demo/scripts/run.py"))

    def test_scan_repository_counts_bytes_lines_skips_ignored_and_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("line 1\nline 2\n", encoding="utf-8")
            (root / "CLAUDE.md").write_text("rule", encoding="utf-8")
            (root / ".cursor" / "rules").mkdir(parents=True)
            (root / ".cursor" / "rules" / "r.mdc").write_text("abc\n", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "README.md").write_text("ignored\n", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("print(1)\n", encoding="utf-8")
            os.symlink(root / "AGENTS.md", root / "GEMINI.md")

            report = inventory.scan_repository(root)
            paths = {item["path"]: item for item in report["files"]}

            self.assertEqual({"AGENTS.md", "CLAUDE.md", ".cursor/rules/r.mdc"}, set(paths))
            self.assertEqual(14, paths["AGENTS.md"]["bytes"])
            self.assertEqual(2, paths["AGENTS.md"]["lines"])
            self.assertEqual(4, paths["CLAUDE.md"]["bytes"])
            self.assertEqual(1, paths["CLAUDE.md"]["lines"])
            self.assertEqual(3, report["totals"]["files"])
            self.assertEqual(22, report["totals"]["bytes"])

    def test_exclude_glob_filters_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("keep\n", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "old.md").write_text("skip\n", encoding="utf-8")

            report = inventory.scan_repository(root, excludes=["docs/*"])
            self.assertEqual(["AGENTS.md"], [item["path"] for item in report["files"]])

    def test_cli_json_and_markdown_and_missing_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("hello\n", encoding="utf-8")

            proc_json = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT_PATH), str(root), "--format", "json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc_json.returncode, proc_json.stderr)
            self.assertEqual(1, len(proc_json.stdout.strip().splitlines()))
            parsed = json.loads(proc_json.stdout)
            self.assertEqual(1, parsed["totals"]["files"])

            proc_md = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT_PATH), str(root), "--format", "markdown"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, proc_md.returncode, proc_md.stderr)
            self.assertIn("`AGENTS.md`", proc_md.stdout)

            proc_err = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT_PATH), str(root / "missing")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(2, proc_err.returncode)


if __name__ == "__main__":
    unittest.main()
