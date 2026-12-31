"""Distribution and guardrail checks for the dev-sns-launch Plugin."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_document_links import local_targets

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGIN = REPO_ROOT / "plugins/dev-sns-launch"
SOURCE = PLUGIN / "skills/dev-sns-launch"
SKILL_FILES = {
    "SKILL.md",
    "agents/openai.yaml",
    "scripts/sns_guard.py",
    "tests/test_sns_guard.py",
    "references/channels.md",
    "references/launch-and-video.md",
    "examples/profile.example.json",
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


class DevSnsLaunchDistributionTests(unittest.TestCase):
    def test_package_contents_are_exact(self) -> None:
        self.assertEqual(SKILL_FILES, files(SOURCE))
        self.assertEqual(
            {".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
            | {f"skills/dev-sns-launch/{name}" for name in SKILL_FILES},
            files(PLUGIN),
        )
        for path in PLUGIN.rglob("*"):
            self.assertFalse(path.is_symlink(), path)

    def test_trigger_text_matches_across_surfaces(self) -> None:
        codex = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        claude = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        description = (SOURCE / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]

        self.assertEqual("dev-sns-launch", codex["name"])
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertEqual(description, claude["description"])
        self.assertEqual(codex["version"], claude["version"])
        self.assertEqual("./skills/", codex["skills"])
        # Both sites forbid AI-written posts, so no surface may offer to draft for them.
        drafting = description.split("For Hacker News", 1)[0] + description.split("SNS 홍보(", 1)[1].split(")", 1)[0]
        for site in ("Hacker News", "Show HN", "GeekNews", "Show GN"):
            self.assertNotIn(site, drafting)
        self.assertIn("the owner writes the text", description)

        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(description, readme)
        self.assertIn("`dev-sns-launch@oozoofrog-plugin`", readme)

        marketplace = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        entry = next(p for p in marketplace["plugins"] if p["name"] == "dev-sns-launch")
        self.assertEqual(description, entry["description"])

        metadata = read_metadata(SOURCE / "agents/openai.yaml")
        self.assertEqual(metadata["display_name"], codex["interface"]["displayName"])
        self.assertEqual(metadata["short_description"], codex["interface"]["shortDescription"])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$dev-sns-launch", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)

        self.assertIn("dev-sns-launch", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("dev-sns-launch", (REPO_ROOT / "README.ko.md").read_text(encoding="utf-8"))
        self.assertIn("## Dev SNS Launch", (REPO_ROOT / "docs/plugin-installation.md").read_text(encoding="utf-8"))

    def test_links_and_public_safety(self) -> None:
        for document in PLUGIN.rglob("*.md"):
            text = document.read_text(encoding="utf-8")
            for target in local_targets(text):
                self.assertTrue((document.parent / target).is_file(), (document, target))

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
