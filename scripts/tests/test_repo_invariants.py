"""Universal repository invariants promoted from agent-facing prose into CI checks."""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_document_links import local_targets

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGINS_ROOT = REPO_ROOT / "plugins"
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".sh", ".js", ".mjs", ".ts"}
EXCLUDED_WALK_PARTS = {"node_modules", "__pycache__", ".git", "evidence"}
EXCLUDED_LINK_PARTS = {"node_modules", "__pycache__", ".git", "evidence", "examples", "evals", "assets"}
FORBIDDEN_PERSONAL_MARKERS = ("/Users/", "@gmail")
NON_DIRECT_SCRIPT_SUFFIXES = {".ts"}
# Hosts load every description into every session and cut the ones that do not fit.
MAX_DESCRIPTION_CHARS = 500
CODEX_HIDDEN_POLICY = "policy:\n  allow_implicit_invocation: false\n"


def parse_openai_yaml(text: str) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("  ") and ": " in line:
            key, value = line.strip().split(": ", 1)
            metadata[key] = json.loads(value)
    return metadata


def find_personal_path_violations(root: Path) -> list[tuple[str, str]]:
    violations: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in EXCLUDED_WALK_PARTS for part in rel_parts):
            continue
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        for marker in FORBIDDEN_PERSONAL_MARKERS:
            if marker in content:
                violations.append((path.relative_to(root).as_posix(), marker))
    return violations


def find_long_descriptions(plugins_root: Path) -> list[tuple[str, int]]:
    """Descriptions over budget, skipping skills the model never sees."""
    long: list[tuple[str, int]] = []
    for skill in sorted(plugins_root.glob("*/skills/*/SKILL.md")):
        frontmatter = skill.read_text(encoding="utf-8").split("\n---", 1)[0]
        if "\ndisable-model-invocation: true" in frontmatter:
            continue
        description = frontmatter.split("\ndescription: ", 1)[1].splitlines()[0]
        if len(description) > MAX_DESCRIPTION_CHARS:
            long.append((skill.relative_to(plugins_root).as_posix(), len(description)))
    return long


def find_codex_visibility_mismatches(plugins_root: Path) -> list[str]:
    """Codex ignores disable-model-invocation. It hides a skill only through agents/openai.yaml."""
    mismatched: list[str] = []
    for skill in sorted(plugins_root.glob("*/skills/*/SKILL.md")):
        frontmatter = skill.read_text(encoding="utf-8").split("\n---", 1)[0]
        hidden = "\ndisable-model-invocation: true" in frontmatter
        policy = skill.parent / "agents" / "openai.yaml"
        hidden_in_codex = policy.is_file() and CODEX_HIDDEN_POLICY in policy.read_text(encoding="utf-8")
        if hidden != hidden_in_codex:
            mismatched.append(skill.relative_to(plugins_root).as_posix())
    return mismatched


def find_broken_skill_links(plugins_root: Path) -> list[tuple[str, str]]:
    broken: list[tuple[str, str]] = []
    resolved_root = plugins_root.resolve()
    for document in sorted(plugins_root.glob("*/skills/**/*.md")):
        rel_parts = document.relative_to(plugins_root).parts
        if any(part in EXCLUDED_LINK_PARTS for part in rel_parts):
            continue
        plugin_root = (resolved_root / rel_parts[0]).resolve()
        for target in local_targets(document.read_text(encoding="utf-8", errors="ignore")):
            resolved = (document.parent / target).resolve()
            try:
                resolved.relative_to(plugin_root)
                within_plugin = True
            except ValueError:
                within_plugin = False
            if not within_plugin or not resolved.exists():
                broken.append((document.relative_to(plugins_root).as_posix(), target))
    return broken


class RepositoryInvariantTests(unittest.TestCase):
    def test_no_symlinks_in_plugins(self) -> None:
        symlinks = [
            p.relative_to(REPO_ROOT).as_posix()
            for p in sorted(PLUGINS_ROOT.rglob("*"))
            if p.is_symlink()
        ]
        self.assertEqual([], symlinks, f"Symlinks are forbidden under plugins/: {symlinks}")

    def test_no_personal_paths_or_emails_in_plugins(self) -> None:
        violations = find_personal_path_violations(PLUGINS_ROOT)
        self.assertEqual([], violations, f"Personal path/email markers found: {violations}")

    def test_personal_path_detector_catches_violation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bad.md").write_text("See /Users/example/file.txt\n", encoding="utf-8")
            self.assertEqual([("bad.md", "/Users/")], find_personal_path_violations(root))

    def test_skill_descriptions_fit_the_always_loaded_budget(self) -> None:
        long = find_long_descriptions(PLUGINS_ROOT)
        self.assertEqual([], long, f"Descriptions over {MAX_DESCRIPTION_CHARS} characters: {long}")

    def test_description_budget_detector_catches_violation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, extra in (("shown", ""), ("hidden", "disable-model-invocation: true\n")):
                skill = root / name / "skills" / name
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text(
                    f"---\nname: {name}\ndescription: {'x' * 501}\n{extra}---\n", encoding="utf-8")
            self.assertEqual([("shown/skills/shown/SKILL.md", 501)], find_long_descriptions(root))

    def test_skills_hidden_from_the_model_are_hidden_in_codex_too(self) -> None:
        mismatched = find_codex_visibility_mismatches(PLUGINS_ROOT)
        self.assertEqual([], mismatched, "Pair disable-model-invocation: true with agents/openai.yaml "
                                         f"containing {CODEX_HIDDEN_POLICY!r}: {mismatched}")

    def test_codex_visibility_detector_catches_both_directions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, extra, policy in (("both", "disable-model-invocation: true\n", True), ("neither", "", False),
                                        ("claude-only", "disable-model-invocation: true\n", False),
                                        ("codex-only", "", True)):
                skill = root / "demo" / "skills" / name
                (skill / "agents").mkdir(parents=True)
                (skill / "SKILL.md").write_text(f"---\nname: {name}\n{extra}---\n", encoding="utf-8")
                if policy:
                    (skill / "agents/openai.yaml").write_text(CODEX_HIDDEN_POLICY, encoding="utf-8")
            self.assertEqual(["demo/skills/claude-only/SKILL.md", "demo/skills/codex-only/SKILL.md"],
                             find_codex_visibility_mismatches(root))

    def test_all_plugin_skill_markdown_links_resolve(self) -> None:
        broken = find_broken_skill_links(PLUGINS_ROOT)
        self.assertEqual([], broken, f"Broken local Markdown links under plugins/*/skills/: {broken}")

    def test_skill_link_detector_catches_broken_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_dir = root / "demo" / "skills" / "demo"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("See [missing](references/nope.md).\n", encoding="utf-8")
            self.assertEqual(
                [("demo/skills/demo/SKILL.md", "references/nope.md")],
                find_broken_skill_links(root),
            )

    def test_skill_link_detector_catches_cross_plugin_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            alpha_dir = root / "alpha" / "skills" / "alpha"
            beta_dir = root / "beta" / "skills" / "beta"
            alpha_dir.mkdir(parents=True)
            beta_dir.mkdir(parents=True)
            (beta_dir / "SKILL.md").write_text("# Beta\n", encoding="utf-8")
            (alpha_dir / "SKILL.md").write_text(
                "See [other](../../../beta/skills/beta/SKILL.md).\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [("alpha/skills/alpha/SKILL.md", "../../../beta/skills/beta/SKILL.md")],
                find_broken_skill_links(root),
            )

    def test_tracked_shebang_scripts_are_executable_in_git_index(self) -> None:
        output = subprocess.run(
            ["git", "ls-files", "-s", "plugins"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        non_exec: list[tuple[str, str]] = []
        for line in output.splitlines():
            meta, rel = line.split("\t", 1)
            mode = meta.split()[0]
            if "/scripts/" not in rel and "/bin/" not in rel:
                continue
            path = REPO_ROOT / rel
            if not path.is_file() or path.suffix.lower() in NON_DIRECT_SCRIPT_SUFFIXES:
                continue
            if path.read_bytes().startswith(b"#!") and mode != "100755":
                non_exec.append((rel, mode))
        self.assertEqual([], non_exec, f"Tracked shebang scripts must be 100755 in Git index: {non_exec}")

    def test_all_marketplace_plugins_align_ui_metadata_and_catalog(self) -> None:
        marketplace = json.loads(
            (REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8")
        )
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

        for entry in marketplace["plugins"]:
            name = entry["name"]
            with self.subTest(plugin=name):
                plugin_root = PLUGINS_ROOT / name
                skill_dir = plugin_root / "skills" / name
                codex = json.loads((plugin_root / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
                yaml_path = skill_dir / "agents" / "openai.yaml"
                self.assertTrue(yaml_path.is_file(), f"Missing {yaml_path}")
                metadata = parse_openai_yaml(yaml_path.read_text(encoding="utf-8"))
                self.assertEqual({"display_name", "short_description", "default_prompt"}, set(metadata))

                iface = codex["interface"]
                self.assertEqual(metadata["display_name"], iface["displayName"])
                self.assertEqual(metadata["short_description"], iface["shortDescription"])
                self.assertIsInstance(iface["defaultPrompt"], list)
                for prompt in iface["defaultPrompt"]:
                    self.assertLessEqual(len(prompt), 128)
                self.assertIn(metadata["default_prompt"], iface["defaultPrompt"])

                self.assertTrue(f"`{name}@oozoofrog-plugin`" in readme, f"Plugin {name} missing from README.md")
                self.assertTrue(name in changelog, f"Plugin {name} missing from CHANGELOG.md")


if __name__ == "__main__":
    unittest.main()
