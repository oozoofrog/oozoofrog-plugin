"""Distribution, token-budget, and isolation checks for the unslop Plugin."""
from __future__ import annotations

import json
import stat
import subprocess
import sys
import unittest
from pathlib import Path

from test_document_links import local_targets

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGIN = REPO_ROOT / "plugins/unslop"
SOURCE = PLUGIN / "skills/unslop"
SKILL_FILES = {
    "SKILL.md",
    "agents/openai.yaml",
    "scripts/unslop_lint.py",
    "tests/test_unslop_lint.py",
    "references/tiers-and-workflow.md",
    "references/locales-cjk-and-se-asia.md",
    "references/locales-europe.md",
    "references/locales-mena-and-south-asia.md",
}
IGNORED = {".DS_Store", "__pycache__"}


def read_metadata(path: Path) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  ") and ": " in line:
            key, value = line.strip().split(": ", 1)
            metadata[key] = json.loads(value)
    return metadata


def files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and not any(part in IGNORED for part in path.parts) and path.suffix != ".pyc"
    }


class UnslopDistributionTests(unittest.TestCase):
    def test_package_contents_and_evals_are_exact(self) -> None:
        self.assertEqual(SKILL_FILES, files(SOURCE))
        self.assertEqual(
            {
                ".codex-plugin/plugin.json",
                ".claude-plugin/plugin.json",
                ".cursor-plugin/plugin.json",
            }
            | {f"skills/unslop/{name}" for name in SKILL_FILES},
            {name for name in files(PLUGIN) if not name.startswith("evals/")},
        )
        evals = PLUGIN / "evals"
        self.assertIn("results/", (evals / ".gitignore").read_text(encoding="utf-8").split())
        eval_readme = (evals / "README.md").read_text(encoding="utf-8")
        cases = [c for c in sorted(evals.iterdir()) if c.name not in {"README.md", ".gitignore", "results"}]
        self.assertGreaterEqual(len(cases), 12)
        for case in cases:
            self.assertTrue((case / "prompt.md").is_file(), case)
            self.assertTrue(list((case / "graders").glob("*.md")), case)
            self.assertIn(case.name, eval_readme, case)
        for path in PLUGIN.rglob("*"):
            self.assertFalse(path.is_symlink(), path)

    def test_trigger_text_and_metadata_match_across_surfaces(self) -> None:
        codex = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        claude = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        cursor = json.loads((PLUGIN / ".cursor-plugin/plugin.json").read_text(encoding="utf-8"))
        skill_text = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
        description = skill_text.split("description: ", 1)[1].splitlines()[0]

        self.assertEqual("unslop", codex["name"])
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertEqual(description, claude["description"])
        self.assertEqual(description, cursor["description"])
        self.assertEqual(codex["version"], claude["version"])
        self.assertEqual(codex["version"], cursor["version"])
        self.assertEqual("./skills/", codex["skills"])
        self.assertEqual("./skills/", cursor["skills"])
        for key in ("mcpServers", "apps", "hooks", "interface", "skills"):
            self.assertNotIn(key, claude)
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)

        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(description, readme)
        self.assertIn("`unslop@oozoofrog-plugin`", readme)

        claude_cat = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        claude_entry = next(p for p in claude_cat["plugins"] if p["name"] == "unslop")
        self.assertEqual(description, claude_entry["description"])

        cursor_cat = json.loads((REPO_ROOT / ".cursor-plugin/marketplace.json").read_text(encoding="utf-8"))
        cursor_entry = next(p for p in cursor_cat["plugins"] if p["name"] == "unslop")
        self.assertEqual(description, cursor_entry["description"])
        self.assertEqual("plugins/unslop", cursor_entry["source"])

        metadata = read_metadata(SOURCE / "agents/openai.yaml")
        self.assertEqual(metadata["display_name"], codex["interface"]["displayName"])
        self.assertEqual(metadata["short_description"], codex["interface"]["shortDescription"])
        self.assertTrue(25 <= len(metadata["short_description"]) <= 64)
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$unslop", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)

        self.assertIn("unslop", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("unslop", (REPO_ROOT / "README.ko.md").read_text(encoding="utf-8"))
        self.assertIn("## Unslop", (REPO_ROOT / "docs/plugin-installation.md").read_text(encoding="utf-8"))

    def test_token_budgets_permissions_and_links(self) -> None:
        skill_text = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(skill_text), 4500)
        for ref in sorted((SOURCE / "references").glob("*.md")):
            self.assertLessEqual(len(ref.read_text(encoding="utf-8")), 12000, ref)

        lint_script = SOURCE / "scripts/unslop_lint.py"
        first_line = lint_script.read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual("#!/usr/bin/env python3", first_line)
        self.assertTrue(lint_script.stat().st_mode & stat.S_IXUSR, "unslop_lint.py must be user-executable")

        mode = subprocess.run(
            ["git", "ls-files", "-s", "plugins/unslop/skills/unslop/scripts/unslop_lint.py"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.split(" ", 1)[0]
        if mode:
            self.assertEqual("100755", mode)

        plugin_resolved = PLUGIN.resolve()
        for document in PLUGIN.rglob("*.md"):
            for target in local_targets(document.read_text(encoding="utf-8")):
                resolved = (document.parent / target).resolve()
                resolved.relative_to(plugin_resolved)
                self.assertTrue(resolved.is_file(), (document, target))

    def test_skill_unit_tests_pass(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-m", "unittest", "discover", "-s", str(SOURCE / "tests"), "-v"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
