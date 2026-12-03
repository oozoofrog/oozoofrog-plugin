"""Distribution checks for the tech-blog-writing Plugin."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_document_links import local_targets

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGIN = REPO_ROOT / "plugins/tech-blog-writing"
SOURCE = PLUGIN / "skills/tech-blog-writing"
SKILL_FILES = {
    "SKILL.md", "agents/openai.yaml", "scripts/check_parity.py", "tests/test_check_parity.py",
    "references/evidence.md", "references/post-shapes.md", "references/korean.md", "references/english.md",
    "references/bilingual.md", "references/example.md",
    "examples/mac-pilot-token-diet/ledger.md", "examples/mac-pilot-token-diet/post.ko.md",
    "examples/mac-pilot-token-diet/post.en.md",
}
IGNORED = {".DS_Store", "__pycache__"}


def read_metadata(path: Path) -> dict[str, str]:
    metadata = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  ") and ": " in line:
            key, value = line.strip().split(": ", 1)
            metadata[key] = json.loads(value)
    return metadata


def files(root: Path) -> set[str]:
    return {path.relative_to(root).as_posix() for path in root.rglob("*")
            if path.is_file() and not any(part in IGNORED for part in path.parts) and path.suffix != ".pyc"}


class TechBlogWritingDistributionTests(unittest.TestCase):
    def test_package_contents_are_exact(self) -> None:
        self.assertEqual(SKILL_FILES, files(SOURCE))
        self.assertEqual({".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
                         | {f"skills/tech-blog-writing/{name}" for name in SKILL_FILES},
                         {name for name in files(PLUGIN) if not name.startswith("evals/")})
        evals = PLUGIN / "evals"
        self.assertIn("results/", (evals / ".gitignore").read_text(encoding="utf-8").split())
        readme = (evals / "README.md").read_text(encoding="utf-8")
        cases = [case for case in sorted(evals.iterdir()) if case.name not in {"README.md", ".gitignore", "results"}]
        self.assertGreaterEqual(len(cases), 12)
        for case in cases:
            self.assertTrue((case / "prompt.md").is_file(), case)
            self.assertTrue(list((case / "graders").glob("*.md")), case)
            self.assertIn(case.name, readme, case)
        for path in PLUGIN.rglob("*"):
            self.assertFalse(path.is_symlink(), path)

    def test_trigger_text_matches_across_surfaces(self) -> None:
        codex = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        claude = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        description = (SOURCE / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        self.assertEqual("tech-blog-writing", codex["name"])
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertEqual(description, claude["description"])
        self.assertEqual(codex["version"], claude["version"])
        self.assertEqual("./skills/", codex["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(description, readme)
        for name in ("korean-tech-writing", "korean-product-writing"):
            self.assertIn(name, description)
        marketplace = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        entry = next(p for p in marketplace["plugins"] if p["name"] == "tech-blog-writing")
        self.assertEqual(description, entry["description"])
        metadata = read_metadata(SOURCE / "agents/openai.yaml")
        self.assertEqual(metadata["display_name"], codex["interface"]["displayName"])
        self.assertEqual(metadata["short_description"], codex["interface"]["shortDescription"])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$tech-blog-writing", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        self.assertIn("tech-blog-writing", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("tech-blog-writing", (REPO_ROOT / "README.ko.md").read_text(encoding="utf-8"))
        self.assertIn("## Tech Blog Writing", (REPO_ROOT / "docs/plugin-installation.md").read_text(encoding="utf-8"))

    def test_links_and_public_safety(self) -> None:
        for document in PLUGIN.rglob("*.md"):
            text = document.read_text(encoding="utf-8")
            for target in local_targets(text):
                self.assertTrue((document.parent / target).is_file(), (document, target))
        for path in PLUGIN.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".py", ".json", ".yaml"}:
                text = path.read_text(encoding="utf-8")
                for marker in ("/Volumes/", "/Users/", "/home/", "@gmail"):
                    self.assertNotIn(marker, text, (path, marker))

    def test_script_is_executable_in_the_index(self) -> None:
        name = "plugins/tech-blog-writing/skills/tech-blog-writing/scripts/check_parity.py"
        mode = subprocess.run(["git", "ls-files", "-s", name], cwd=REPO_ROOT, capture_output=True,
                              text=True).stdout.split(" ", 1)[0]
        self.assertEqual("100755", mode, "check_parity.py must be tracked with the executable bit")

    def test_skill_tests_pass(self) -> None:
        result = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests"],
                                cwd=SOURCE, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
