from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SWIFT_PLUGIN_ROOT = REPO_ROOT / "plugins" / "swift-intelligence"
SWIFT_PLUGIN_SKILL = SWIFT_PLUGIN_ROOT / "skills" / "swift-intelligence"
IGNORED_NAMES = {".DS_Store", "__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}

def skill_root(name: str) -> Path:
    """The Plugin copy is the only source of each skill."""
    return REPO_ROOT / "plugins" / name / "skills" / name


def tracked_files(root: Path) -> set[str]:
    output = subprocess.run(["git", "ls-files", "-z", "--", "."], cwd=root, check=True,
                            capture_output=True).stdout.decode("utf-8")
    return {name for name in output.split("\0") if name}


def tree_files(root: Path) -> dict[str, tuple[int, bytes]]:
    files: dict[str, tuple[int, bytes]] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED_NAMES or " 2." in part for part in relative.parts):
            continue
        if path.is_file() and path.suffix not in IGNORED_SUFFIXES:
            files[relative.as_posix()] = (path.stat().st_mode & 0o777, path.read_bytes())
    return files

class PluginDistributionTests(unittest.TestCase):
    def test_marketplace_points_to_available_plugins(self) -> None:
        marketplace = json.loads(
            (REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8")
        )
        self.assertEqual("oozoofrog-plugin", marketplace["name"])
        self.assertEqual("oozoofrog-plugin", marketplace["interface"]["displayName"])
        self.assertEqual(
            ['swift-intelligence', 'local-ai-studio', 'jev-client', 'korean-product-writing', 'interface-first-design', 'winpilot', 'c4fy', 'refactor', 'high-council-implementation', 'openai-decisions', 'handoff', 'model-advisor', 'model-fit-review', 'apple-app-design-audit', 'review-moment', 'wild-reading-coach-builder', 'fstack', 'project-wiki', 'korean-tech-writing', 'hillclimb-orchestrator', 'plugin-doctor', 'tech-blog-writing', 'agent-context-audit', 'dev-sns-launch', 'unslop', 'ux-flow-audit'],
            [plugin["name"] for plugin in marketplace["plugins"]],
        )
        for entry in marketplace["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertEqual(
                    {"source": "local", "path": f"./plugins/{entry['name']}"},
                    entry["source"],
                )
                self.assertEqual("AVAILABLE", entry["policy"]["installation"])
                self.assertEqual("ON_INSTALL", entry["policy"]["authentication"])
                self.assertEqual("Productivity", entry["category"])
                plugin_root = REPO_ROOT / entry["source"]["path"]
                manifest = json.loads(
                    (plugin_root / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
                )
                self.assertEqual(entry["name"], manifest["name"])
                if "repository" in manifest:
                    self.assertEqual("https://github.com/oozoofrog/oozoofrog-plugin", manifest["repository"])
                skill_root = plugin_root / manifest["skills"] / entry["name"]
                self.assertTrue((skill_root / "SKILL.md").is_file())

    def test_claude_marketplace_mirrors_codex_marketplace(self) -> None:
        codex = json.loads((REPO_ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        claude = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(codex["name"], claude["name"])
        self.assertEqual("oozoofrog", claude["owner"]["name"])
        self.assertEqual([p["name"] for p in codex["plugins"]], [p["name"] for p in claude["plugins"]])
        for entry in claude["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertEqual(f"./plugins/{entry['name']}", entry["source"])
                plugin_root = REPO_ROOT / entry["source"]
                codex_manifest = json.loads((plugin_root / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
                manifest = json.loads((plugin_root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
                for key in ("name", "version", "description"):
                    self.assertEqual(codex_manifest[key], manifest[key])
                self.assertEqual(codex_manifest["description"], entry["description"])
                self.assertEqual("https://github.com/oozoofrog/oozoofrog-plugin", manifest["repository"])
                self.assertNotIn("interface", manifest)
                self.assertNotIn("skills", manifest)
                self.assertTrue((plugin_root / "skills" / entry["name"] / "SKILL.md").is_file())
                codex_mcp_path = plugin_root / ".mcp.json"
                if not codex_mcp_path.is_file():
                    self.assertNotIn("mcpServers", manifest)
                    continue
                codex_servers = json.loads(codex_mcp_path.read_text(encoding="utf-8"))["mcpServers"]
                self.assertEqual(set(codex_servers), set(manifest["mcpServers"]))
                for name, server in manifest["mcpServers"].items():
                    codex_server = codex_servers[name]
                    self.assertEqual(codex_server["command"], server["command"])
                    self.assertEqual("${CLAUDE_PLUGIN_ROOT}", server["cwd"])
                    expected_args = [
                        "${CLAUDE_PLUGIN_ROOT}/" + arg[2:] if arg.startswith("./") else arg
                        for arg in codex_server["args"]
                    ]
                    self.assertEqual(expected_args, server["args"])

    def test_openai_decisions_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("openai-decisions")
        plugin = REPO_ROOT / "plugins/openai-decisions"
        manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text().splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        self.assertEqual(metadata["display_name"], manifest["interface"]["displayName"])
        self.assertEqual(metadata["short_description"], manifest["interface"]["shortDescription"])
        self.assertEqual([metadata["default_prompt"]], manifest["interface"]["defaultPrompt"])
        self.assertIn(manifest["description"], (REPO_ROOT / "README.md").read_text())
        for root in (source, plugin):
            for path in root.rglob("*"):
                self.assertFalse(path.is_symlink(), path)
            for document in root.rglob("*.md"):
                self.assertNotIn("/Users/oozoofrog", document.read_text())
                for target in local_targets(document.read_text()):
                    self.assertTrue((document.parent / target).is_file(), (document, target))

    def test_project_wiki_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("project-wiki")
        plugin = REPO_ROOT / "plugins/project-wiki"
        files = set(tree_files(source))
        for required in ("SKILL.md", "agents/openai.yaml", "scripts/wiki_init.py", "scripts/wiki_lint.py",
                         "scripts/wiki_sources.py", "scripts/wiki_guides.py", "scripts/schema_v1.json", "tests/test_wiki_lint.py",
                         "references/schema.md", "references/capture.md", "references/seed.md", "references/retro.md",
                         "assets/vault/ko/위키 사용법.md", "assets/vault/ko/00 대시보드/교훈.base"):
            self.assertIn(required, files)
        self.assertEqual({".codex-plugin/plugin.json", ".claude-plugin/plugin.json"} | {f"skills/project-wiki/{p}" for p in files},
                         {p for p in tree_files(plugin) if not p.startswith("evals/")})
        evals = plugin / "evals"
        self.assertIn("results/", (evals / ".gitignore").read_text().split())
        for case in sorted(evals.iterdir()):
            if case.name in {"README.md", ".gitignore", "_fixtures"}:
                continue
            self.assertTrue((case / "prompt.md").is_file(), case)
            self.assertTrue(list((case / "graders").glob("*.md")), case)
            self.assertIn(case.name, (evals / "README.md").read_text(), case)
        manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        self.assertEqual("./skills/", manifest["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, manifest)
        description = (source / "SKILL.md").read_text().split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, manifest["description"])
        self.assertEqual(description, manifest["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text())
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text().splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        self.assertEqual(metadata["display_name"], manifest["interface"]["displayName"])
        self.assertEqual(metadata["short_description"], manifest["interface"]["shortDescription"])
        self.assertEqual([metadata["default_prompt"]], manifest["interface"]["defaultPrompt"])
        self.assertIn("$project-wiki", metadata["default_prompt"])
        for name in ("wiki_init.py", "wiki_lint.py", "wiki_sources.py", "wiki_guides.py"):
            mode = subprocess.run(["git", "ls-files", "-s", f"plugins/project-wiki/skills/project-wiki/scripts/{name}"],
                                  cwd=REPO_ROOT, capture_output=True, text=True).stdout.split(" ", 1)[0]
            if mode:
                self.assertEqual("100755", mode, name)
        for document in source.rglob("*.md"):
            self.assertNotIn("/Users/", document.read_text(), document)
            if "assets" in document.parts:
                continue
            for target in local_targets(document.read_text()):
                self.assertTrue((document.parent / target).is_file(), (document, target))

    def test_refactor_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("refactor")
        plugin = REPO_ROOT / "plugins/refactor"
        expected = {"SKILL.md", "agents/openai.yaml", "references/swift.md", "references/swiftlint-build.md"}
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual({".codex-plugin/plugin.json", ".claude-plugin/plugin.json"} | {f"skills/refactor/{p}" for p in expected}, set(tree_files(plugin)))
        refactor_manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        self.assertEqual("refactor", refactor_manifest["name"])
        self.assertEqual("0.2.0", refactor_manifest["version"])
        self.assertEqual("./skills/", refactor_manifest["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, refactor_manifest)
        description = (source / "SKILL.md").read_text().split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, refactor_manifest["description"])
        self.assertEqual(description, refactor_manifest["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text())
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text().splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], refactor_manifest["interface"][json_key])
        self.assertEqual([metadata["default_prompt"]], refactor_manifest["interface"]["defaultPrompt"])
        self.assertIn("$refactor", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        for root in (source, plugin):
            for path in root.rglob("*"):
                self.assertFalse(path.is_symlink(), path)
            for document in root.rglob("*.md"):
                for target in local_targets(document.read_text()):
                    self.assertTrue((document.parent / target).is_file(), (document, target))

    def test_handoff_distribution(self) -> None:
        source = skill_root("handoff")
        plugin = REPO_ROOT / "plugins/handoff"
        expected = {"SKILL.md", "agents/openai.yaml", "scripts/ctx.py", "scripts/ctx_hook.py",
                    "scripts/ctxlib.py", "tests/test_ctx.py"}
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual({".codex-plugin/plugin.json", ".claude-plugin/plugin.json", "claude-hooks/hooks.json"}
                         | {f"skills/handoff/{path}" for path in expected}, set(tree_files(plugin)))
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        claude = json.loads((plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        # Hooks are Claude Code only: Codex discovers hooks/hooks.json, so they live in claude-hooks/.
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        self.assertFalse((plugin / "hooks").exists())
        self.assertEqual("./claude-hooks/hooks.json", claude["hooks"])
        hooks = json.loads((plugin / "claude-hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
        events = {"SessionStart": "session-start", "PreCompact": "pre-compact", "PostCompact": "post-compact"}
        self.assertEqual(set(events), set(hooks))
        for event, arg in events.items():
            (entry,) = hooks[event]
            (hook,) = entry["hooks"]
            self.assertEqual(
                f'python3 -I -B "${{CLAUDE_PLUGIN_ROOT}}/skills/handoff/scripts/ctx_hook.py" {arg}', hook["command"])
            self.assertLessEqual(hook["timeout"], 5)
        self.assertTrue((plugin / "skills/handoff/scripts/ctx_hook.py").is_file())
        description = (source / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], codex["interface"][json_key])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$handoff", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)

    def test_model_fit_review_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("model-fit-review")
        plugin = REPO_ROOT / "plugins/model-fit-review"
        scripts = ("mfrlib.py", "extract_t3.py", "extract_logs.py", "snapshot_db.py", "export_items.py",
                   "episodes.py", "score_practice.py", "sample_final_messages.py")
        expected = {"SKILL.md", "agents/openai.yaml", "scripts/build_tables.sql", "tests/test_mfr.py",
                    "tests/fixtures/session-a.jsonl", "tests/fixtures/session-b.jsonl"} | {f"scripts/{name}" for name in scripts} | {
                    f"references/{name}.md" for name in ("procedure", "rubrics", "cards", "replay-and-judge", "lessons")}
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual({".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
                         | {f"skills/model-fit-review/{path}" for path in expected}, set(tree_files(plugin)))
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("./skills/", codex["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        description = (source / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("model-fit-review", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], codex["interface"][json_key])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$model-fit-review", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        for name in scripts:
            if name == "mfrlib.py":
                continue
            mode = subprocess.run(["git", "ls-files", "-s", f"plugins/model-fit-review/skills/model-fit-review/scripts/{name}"],
                                  cwd=REPO_ROOT, capture_output=True, text=True).stdout.split(" ", 1)[0]
            if mode:
                self.assertEqual("100755", mode, name)
        # Public repository: no machine paths or personal data in the package.
        for path in plugin.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and path.suffix in {".md", ".py", ".sql", ".json", ".jsonl", ".yaml"}:
                text = path.read_text(encoding="utf-8")
                for marker in ("/Volumes/", "/Users/", "/home/", "@gmail"):
                    self.assertNotIn(marker, text, (path, marker))
        for document in source.rglob("*.md"):
            for target in local_targets(document.read_text(encoding="utf-8")):
                self.assertTrue((document.parent / target).is_file(), (document, target))
        result = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests"],
                                cwd=source, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr[-2000:])

    def test_hillclimb_orchestrator_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("hillclimb-orchestrator")
        plugin = REPO_ROOT / "plugins/hillclimb-orchestrator"
        expected = {
            "SKILL.md",
            "agents/openai.yaml",
            "references/prompt-templates.md",
            "scripts/check-hillclimb-quota.py",
            "tests/test_check_hillclimb_quota.py",
        }
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual(
            {".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
            | {f"skills/hillclimb-orchestrator/{path}" for path in expected},
            set(tree_files(plugin)),
        )
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("hillclimb-orchestrator", codex["name"])
        self.assertEqual("0.1.1", codex["version"])
        self.assertEqual("./skills/", codex["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        raw_desc = (source / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        description = json.loads(raw_desc) if raw_desc.startswith('"') else raw_desc
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("hillclimb-orchestrator", (REPO_ROOT / "README.ko.md").read_text(encoding="utf-8"))
        self.assertIn("hillclimb-orchestrator", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("hillclimb-orchestrator", (REPO_ROOT / "docs/plugin-installation.md").read_text(encoding="utf-8"))
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], codex["interface"][json_key])
        self.assertTrue(25 <= len(metadata["short_description"]) <= 64)
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$hillclimb-orchestrator", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        quota_script = source / "scripts/check-hillclimb-quota.py"
        self.assertTrue(quota_script.stat().st_mode & 0o111)
        mode = subprocess.run(
            ["git", "ls-files", "-s", "plugins/hillclimb-orchestrator/skills/hillclimb-orchestrator/scripts/check-hillclimb-quota.py"],
            cwd=REPO_ROOT, capture_output=True, text=True,
        ).stdout.split(" ", 1)[0]
        if mode:
            self.assertEqual("100755", mode)
        for path in plugin.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and path.suffix in {".md", ".py", ".json", ".yaml"}:
                text = path.read_text(encoding="utf-8")
                for marker in ("/Volumes/", "/Users/", "/home/", "@gmail"):
                    self.assertNotIn(marker, text, (path, marker))
        for document in source.rglob("*.md"):
            for target in local_targets(document.read_text(encoding="utf-8")):
                self.assertTrue((document.parent / target).is_file(), (document, target))
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=source, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr[-2000:])

    def test_plugin_doctor_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("plugin-doctor")
        plugin = REPO_ROOT / "plugins/plugin-doctor"
        expected = {
            "SKILL.md",
            "agents/openai.yaml",
            "references/checks-and-prescriptions.md",
            "references/safety-gates.md",
            "scripts/doctor_scan.py",
            "tests/test_doctor.py",
        }
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual(
            {".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
            | {f"skills/plugin-doctor/{path}" for path in expected},
            set(tree_files(plugin)),
        )
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("./skills/", codex["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        description = (source / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("plugin-doctor", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], codex["interface"][json_key])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$plugin-doctor", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        mode = subprocess.run(
            ["git", "ls-files", "-s", "plugins/plugin-doctor/skills/plugin-doctor/scripts/doctor_scan.py"],
            cwd=REPO_ROOT, capture_output=True, text=True,
        ).stdout.split(" ", 1)[0]
        if mode:
            self.assertEqual("100755", mode)
        for path in plugin.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and path.suffix in {".md", ".py", ".json", ".yaml"}:
                content = path.read_text(encoding="utf-8")
                for bad in ("/Volumes/", "/Users/", "/home/", "@gmail"):
                    self.assertNotIn(bad, content, (path, bad))
        for document in source.rglob("*.md"):
            for target in local_targets(document.read_text(encoding="utf-8")):
                self.assertTrue((document.parent / target).is_file(), (document, target))
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=source, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr[-2000:])

    def test_agent_context_audit_distribution(self) -> None:
        from test_document_links import local_targets
        source = skill_root("agent-context-audit")
        plugin = REPO_ROOT / "plugins/agent-context-audit"
        expected = {
            "SKILL.md",
            "agents/openai.yaml",
            "references/ablation-protocol.md",
            "scripts/inventory.py",
            "scripts/ablation_kit.py",
            "tests/test_inventory.py",
            "tests/test_ablation_kit.py",
        }
        self.assertEqual(expected, set(tree_files(source)))
        self.assertEqual(
            {".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
            | {f"skills/agent-context-audit/{path}" for path in expected},
            {p for p in tree_files(plugin) if not p.startswith("evals/")},
        )
        evals = plugin / "evals"
        self.assertIn("results/", (evals / ".gitignore").read_text(encoding="utf-8").split())
        eval_readme = (evals / "README.md").read_text(encoding="utf-8")
        cases = [c for c in sorted(evals.iterdir()) if c.name not in {"README.md", ".gitignore", "results"}]
        self.assertGreaterEqual(len(cases), 8)
        for case in cases:
            self.assertTrue((case / "prompt.md").is_file(), case)
            self.assertTrue(list((case / "graders").glob("*.md")), case)
            self.assertIn(case.name, eval_readme, case)
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("./skills/", codex["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, codex)
        description = (source / "SKILL.md").read_text(encoding="utf-8").split("description: ", 1)[1].splitlines()[0]
        self.assertEqual(description, codex["description"])
        self.assertEqual(description, codex["interface"]["longDescription"])
        self.assertIn(description, (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("agent-context-audit", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        metadata = {}
        for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith("  ") and ": " in line:
                key, value = line.strip().split(": ", 1)
                metadata[key] = json.loads(value)
        for yaml_key, json_key in (("display_name", "displayName"), ("short_description", "shortDescription")):
            self.assertEqual(metadata[yaml_key], codex["interface"][json_key])
        self.assertEqual([metadata["default_prompt"]], codex["interface"]["defaultPrompt"])
        self.assertIn("$agent-context-audit", metadata["default_prompt"])
        self.assertLessEqual(len(metadata["default_prompt"]), 128)
        for rel_script in (
            "plugins/agent-context-audit/skills/agent-context-audit/scripts/inventory.py",
            "plugins/agent-context-audit/skills/agent-context-audit/scripts/ablation_kit.py",
        ):
            self.assertTrue((REPO_ROOT / rel_script).stat().st_mode & 0o111, rel_script)
            mode = subprocess.run(
                ["git", "ls-files", "-s", rel_script],
                cwd=REPO_ROOT, capture_output=True, text=True,
            ).stdout.split(" ", 1)[0]
            self.assertEqual("100755", mode, f"{rel_script} must be tracked with executable mode 100755")
        for path in plugin.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and path.suffix in {".md", ".py", ".json", ".yaml"}:
                content = path.read_text(encoding="utf-8")
                for bad in ("/Volumes/", "/Users/", "/home/", "@gmail"):
                    self.assertNotIn(bad, content, (path, bad))
        for document in source.rglob("*.md"):
            for target in local_targets(document.read_text(encoding="utf-8")):
                self.assertTrue((document.parent / target).is_file(), (document, target))
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=source, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr[-2000:])

    def test_c4fy_distribution(self) -> None:
        source = mirror = skill_root("c4fy")
        manifest = json.loads((REPO_ROOT / "plugins/c4fy/.codex-plugin/plugin.json").read_text())
        self.assertEqual(manifest["version"], json.loads((source / "package.json").read_text())["version"])
        self.assertIn("description: " + manifest["description"], (source / "SKILL.md").read_text())
        self.assertEqual(manifest["description"], manifest["interface"]["longDescription"])
        self.assertIn("$c4fy", (source / "agents/openai.yaml").read_text())
        self.assertIn("C1/C2/C3/C4", (REPO_ROOT / "README.md").read_text())
        self.assertIn("C1·C2·C3·C4", (source / "agents/openai.yaml").read_text())
        self.assertIn("code", (source / "references/model.md").read_text())
        for name in ("bin/c4fy.mjs", "lib/model.mjs", "lib/layout.mjs", "lib/render.mjs",
                     "assets/viewer.js", "assets/viewer.css", "references/model.md", "LICENSE"):
            self.assertTrue((mirror / name).is_file(), name)
        self.assertTrue((mirror / "bin/c4fy.mjs").stat().st_mode & 0o111)
        self.assertNotIn("dependencies", json.loads((source / "package.json").read_text()))

    def test_c4fy_documented_scope_matches_ui_levels(self) -> None:
        metadata = (skill_root("c4fy") / "agents/openai.yaml").read_text(encoding="utf-8")
        short = next(line.split(": ", 1)[1] for line in metadata.splitlines()
                     if line.strip().startswith("short_description:"))
        levels = re.findall(r"\bC[1-4]\b", json.loads(short))
        self.assertEqual(["C1", "C2", "C3", "C4"], levels)
        for name, code_scope in (("README.md", "optional component-level code structure"),
                                 ("README.ko.md", "컴포넌트 내부의 코드")):
            with self.subTest(document=name):
                section = (REPO_ROOT / name).read_text(encoding="utf-8").split("## C4fy\n", 1)[1].split("\n## ", 1)[0]
                self.assertIn("/".join(levels), section)
                self.assertIn(code_scope, section)
                self.assertNotRegex(section, r"C4 코드[^.\n]*(?:대상이 아닙니다|제외)")

    def test_winpilot_distribution(self) -> None:
        from test_document_links import local_targets
        plugin = REPO_ROOT / "plugins/winpilot"
        source = skill_root("winpilot")
        manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        runtime = json.loads((source / "runtime/distribution.json").read_text())
        self.assertEqual(manifest["version"].split("+")[0], runtime["version"])
        self.assertIn("windows-pilot.exe", runtime["files"])
        self.assertRegex(runtime["sha256"], r"^[a-f0-9]{64}$")
        self.assertIn("<Version>" + runtime["version"] + "</Version>", (source / "tool/WindowsPilot.csproj").read_text())
        config = json.loads((plugin / ".mcp.json").read_text())["mcpServers"]["winpilot"]
        self.assertTrue((plugin / config["args"][2]).is_file())
        self.assertEqual("-Stdio", config["args"][3])
        metadata = dict(line.strip().split(": ", 1) for line in (source / "agents/openai.yaml").read_text(encoding="utf-8").splitlines() if line.startswith("  "))
        self.assertEqual(json.loads(metadata["display_name"]), manifest["interface"]["displayName"])
        self.assertEqual(json.loads(metadata["short_description"]), manifest["interface"]["shortDescription"])
        self.assertIn(json.loads(metadata["default_prompt"]), manifest["interface"]["defaultPrompt"])
        self.assertIn("WinPilot", (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("WinPilot", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        for root in (source,):
            for document in root.rglob("*.md"):
                if any(part in {"evidence", "bin", "obj", "artifacts"} for part in document.relative_to(root).parts):
                    continue
                for target in local_targets(document.read_text(encoding="utf-8")):
                    self.assertTrue((document.parent / target).exists(), (document, target))
        files = tracked_files(source)
        self.assertFalse(any(part in {"bin", "obj", "artifacts", "evidence"} for name in files for part in Path(name).parts))
        self.assertNotIn("game-start-reference.png", runtime["files"])


    def test_mac_automation_packages_are_external(self) -> None:
        for name in ("mac-computer-use", "simulator-pilot"):
            self.assertFalse((REPO_ROOT / name).exists())
            self.assertFalse((REPO_ROOT / "plugins" / name).exists())
        self.assertIn("https://github.com/oozoofrog/mac-pilot", (REPO_ROOT / "README.md").read_text())


    def test_plugins_are_the_only_skill_source(self) -> None:
        marketplace = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        for entry in marketplace["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertTrue((skill_root(entry["name"]) / "SKILL.md").is_file())
                self.assertEqual(set(), tracked_files(REPO_ROOT / entry["name"]) if (REPO_ROOT / entry["name"]).is_dir() else set())
        self.assertFalse((REPO_ROOT / "scripts/sync_skill_mirrors.py").exists())

    def test_retired_packages_are_not_distributed(self) -> None:
        for name in ("gptplease", "gptpro", "gptwork", "astra-orchestrator", "jev-start", "jev-blender-use", "jev-computer-use", "jev-native", "astra-implementation-prompt",
                     "astra-team-building", "figma-computer-use", "session-continuity",
                     "ponytail-beck-tdd", "unreal-agent",
                     "team-coordination", "audit", "outcome-brief", "verify-work",
                     "choice-interview", "obsidian-projects", "korean-travel-guidebook",
                     "auto-flow", "guided-execution", "evidence-first-engineering"):
            self.assertFalse((REPO_ROOT / name / "SKILL.md").exists())
            self.assertFalse((REPO_ROOT / "plugins" / name / ".codex-plugin" / "plugin.json").exists())

    def test_local_ai_studio_distribution(self) -> None:
        source = mirror = skill_root("local-ai-studio")
        plugin = REPO_ROOT / "plugins" / source.name
        skill_files = {"SKILL.md", "agents/openai.yaml", "references/cli-workflows.md", "references/mlx-audio-direct.md", "references/setup.md", "references/whisper.md"}
        self.assertEqual(skill_files, set(tree_files(source)))
        # Exact allowlist excludes weights, generated media, credentials and binaries.
        self.assertEqual(
            {".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
            | {f"skills/{source.name}/{relative}" for relative in skill_files},
            set(tree_files(plugin)),
        )
        for root in (source, plugin):
            for path in root.rglob("*"):
                self.assertFalse(path.is_symlink(), path)
        manifest = json.loads((plugin / ".codex-plugin" / "plugin.json").read_text())
        self.assertEqual(source.name, manifest["name"])
        self.assertEqual("0.3.1", manifest["version"].split("+")[0])
        self.assertEqual("./skills/", manifest["skills"])
        for key in ("mcpServers", "apps", "hooks"):
            self.assertNotIn(key, manifest)
        prompts = manifest["interface"]["defaultPrompt"]
        self.assertIsInstance(prompts, list)
        self.assertTrue(1 <= len(prompts) <= 3)
        for prompt in prompts:
            self.assertIsInstance(prompt, str)
            self.assertIn("$local-ai-studio", prompt)
            self.assertLessEqual(len(prompt), 128)
        from test_document_links import local_targets
        for root in (source, mirror):
            for document in root.rglob("*.md"):
                for target in local_targets(document.read_text(encoding="utf-8")):
                    self.assertTrue((document.parent / target).exists(), (document, target))

    def test_local_ai_studio_discovery_metadata(self) -> None:
        source = skill_root("local-ai-studio")
        # This package uses only JSON-compatible quoted YAML scalars, no dependencies
        # or explicit-only policy: normal automatic skill discovery remains enabled.
        lines = (source / "agents" / "openai.yaml").read_text().splitlines()
        self.assertEqual(["interface:"], [line for line in lines if line and not line.startswith(" ")])
        scalars = {}
        for line in lines:
            if line.startswith("  "):
                key, value = line.strip().split(": ", 1)
                scalars[key] = json.loads(value)
        self.assertEqual({"display_name", "short_description", "default_prompt"}, set(scalars))
        manifest = json.loads(
            (REPO_ROOT / "plugins" / source.name / ".codex-plugin" / "plugin.json").read_text()
        )
        self.assertEqual(manifest["interface"]["displayName"], scalars["display_name"])
        self.assertEqual(manifest["interface"]["shortDescription"], scalars["short_description"])
        self.assertTrue(25 <= len(scalars["short_description"]) <= 64)
        self.assertIn(scalars["default_prompt"], manifest["interface"]["defaultPrompt"])

    def test_swift_intelligence_plugin_loads_skill_and_mcp_server(self) -> None:
        manifest = json.loads(
            (SWIFT_PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual("swift-intelligence", manifest["name"])
        self.assertEqual("0.1.0+codex.20260904035318", manifest["version"])
        self.assertEqual("./skills/", manifest["skills"])
        self.assertEqual("./.mcp.json", manifest["mcpServers"])
        self.assertTrue((SWIFT_PLUGIN_SKILL / "SKILL.md").is_file())

        mcp_config = json.loads((SWIFT_PLUGIN_ROOT / ".mcp.json").read_text(encoding="utf-8"))
        server = mcp_config["mcpServers"]["swift-intelligence"]
        self.assertEqual("python3", server["command"])
        self.assertEqual(["./scripts/swift_intelligence_mcp.py"], server["args"])
        self.assertEqual(".", server["cwd"])
        self.assertTrue(server["enabled"])
        self.assertTrue((SWIFT_PLUGIN_ROOT / "scripts" / "swift_intelligence_mcp.py").is_file())

if __name__ == "__main__":
    unittest.main()
