import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from test_document_links import local_targets

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/fstack"
SKILLS = PACKAGE / "skills"
# The separate unslop Plugin shares its name with the old edit-prose command.
CURRENT_NAMES = {"unslop"}
# These also appear as ordinary words in code or bold, so only a command form counts.
WORDS = {"how", "why", "correct", "reflect", "teach", "recall"}
# A candidate that reads the old skill name learns that it is being compared.
QUOTED_OLD_NAMES = {("eval.md", "arena")}


def old_command_names() -> set[str]:
    guide = (PACKAGE / "commands.ko.md").read_text(encoding="utf-8")
    return set(re.findall(r"\| `([a-z-]+)` \|$", guide, re.M)) - CURRENT_NAMES


def old_names_in(text: str, names: set[str]) -> list[str]:
    """Old commands written as an instruction: `arena`, **arena**, /how, fstack:how, "Use how for", "fstack's how"."""
    def any_of(choices: set[str]) -> str:
        return "(" + "|".join(sorted(map(re.escape, choices), key=len, reverse=True)) + ")"
    name, distinct = any_of(names), any_of(names - WORDS)
    forms = (rf"`{distinct}`", rf"\*\*{distinct}\*\*", rf"(?<![\w.)</-])/{name}(?![\w/-])",
             rf"\bfstack:{name}(?![\w-])", rf"\bUse {name} for\b", rf"\bfstack's {name}\b")
    return sorted({found for form in forms for found in re.findall(form, text)})


class PortableWorkflows(unittest.TestCase):
    def test_packages_and_local_routes(self):
        sources = list(SKILLS.glob("*/SKILL.md"))
        self.assertEqual(len(sources), 60)
        self.assertEqual(len(list(SKILLS.glob("principle-*/SKILL.md"))), 25)
        self.assertEqual(len(list((SKILLS / "run-engineering-workflow/playbooks").glob("*.md"))), 22)
        self.assertEqual(len(list((PACKAGE / "agents").glob("*.md"))), 2)
        for source in sources:
            self.assertIn("name: " + source.parent.name + "\n", source.read_text())
        for path in [PACKAGE / "README.md", *SKILLS.rglob("*.md")]:
            for target in local_targets(path.read_text()):
                with self.subTest(path=path, target=target):
                    self.assertTrue((path.parent / target).exists())
        catalog = json.loads((ROOT / ".cursor-plugin/marketplace.json").read_text())
        entry = next(x for x in catalog["plugins"] if x["name"] == "fstack")
        self.assertEqual(ROOT / entry["source"], PACKAGE)
        for host in ("claude", "codex", "cursor"):
            manifest = json.loads((PACKAGE / f".{host}-plugin/plugin.json").read_text())
            self.assertEqual(manifest["version"], "3.0.0")
            self.assertIn(manifest["description"], (SKILLS / "fstack/SKILL.md").read_text())

    def test_specialist_index_reaches_every_bundled_workflow(self):
        index = SKILLS / "fstack/references/workflows.md"
        destinations = {(index.parent / target).resolve() for target in local_targets(index.read_text())}
        for entry in ("fstack", "find-workflows"):
            source = SKILLS / entry / "SKILL.md"
            targets = {(source.parent / target).resolve() for target in local_targets(source.read_text())}
            self.assertIn(index, targets)
        for skill in SKILLS.glob("*/SKILL.md"):
            if not skill.parent.name.startswith("principle-"):
                with self.subTest(workflow=skill.parent.name):
                    self.assertIn(skill, destinations)

    def test_rename_guide_covers_every_direct_command(self):
        guide = PACKAGE / "commands.ko.md"
        destinations = {(guide.parent / target).resolve() for target in local_targets(guide.read_text())}
        expected = set(SKILLS.glob("*/SKILL.md")) - {SKILLS / "fstack/SKILL.md"}
        self.assertEqual(destinations, expected)

    def test_instructions_use_current_command_names(self):
        names = old_command_names()
        self.assertGreater(len(names), 50)
        fstack = [PACKAGE / "README.md", *(PACKAGE / "agents").glob("*.md"), *SKILLS.rglob("*.md")]
        siblings = [p for p in (ROOT / "plugins").glob("*/skills/**/*.md") if "fstack" in p.read_text(encoding="utf-8")]
        stale = {}
        for path in {*fstack, *siblings}:
            text = path.read_text(encoding="utf-8")
            if path not in fstack:
                text = "\n".join(re.findall(r"fstack(?:'s |:)[a-z-]+", text))
            found = [n for n in old_names_in(text, names) if (path.name, n) not in QUOTED_OLD_NAMES]
            if found:
                stale[path.relative_to(ROOT).as_posix()] = found
        self.assertEqual({}, stale)

    def test_old_name_detector_separates_commands_from_words(self):
        names = {"how", "why", "arena"}
        for text in ("Use how for behavior.", "Run `arena` first.", "Run the **arena** skill.", "ask /why",
                     "fstack's why", "Run `/fstack:how`.", "$fstack:arena"):
            with self.subTest(text=text):
                self.assertEqual(1, len(old_names_in(text, names)))
        for text in ("Explain how and why.", "The `arena runners` role.", "docs/how/x.md", '"arena this"',
                     "| `why` | reason |", "Label it **why**.", "<why>text</why>"):
            with self.subTest(text=text):
                self.assertEqual([], old_names_in(text, names))

    def test_every_workflow_reference_file_is_linked(self):
        texts = {path: path.read_text(encoding="utf-8") for path in SKILLS.rglob("*.md")}
        linked = {(path.parent / target).resolve() for path, text in texts.items() for target in local_targets(text)}
        mentioned = "\n".join(texts.values())
        orphans = [path.relative_to(SKILLS).as_posix() for path in SKILLS.glob("*/references/*.md")
                   if path.resolve() not in linked and f"references/{path.name}" not in mentioned]
        self.assertEqual([], orphans)

    def test_settings_import_round_trip_and_profile_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            env = dict(os.environ, HOME=d, USERPROFILE=d, XDG_CONFIG_HOME=str(root / "config"))
            env.pop("FSTACK_MODELS", None)
            rule = root / ".cursor/rules/pstack-models.mdc"
            rule.parent.mkdir(parents=True)
            original = "# budget: medium (high)\narena runners: first high, inherit-parent\n"
            rule.write_text(original)
            def models(host, *args, data=None, check=True):
                return subprocess.run([sys.executable, str(SKILLS / "configure-models/scripts/models.py"),
                                       "--host", host, *args], env=env, input=data,
                                      capture_output=True, text=True, check=check)
            previous = models("cursor", "show").stdout
            self.assertEqual(json.loads(previous)["roles"]["arena runners"], ["first high", "inherit-parent"])
            for _ in range(2):
                models("cursor", "save", data=previous)
            self.assertEqual(json.loads(models("cursor", "role", "arena runners").stdout)["budget"], "medium")
            self.assertEqual(models("cursor", "show").stdout, previous)
            self.assertNotEqual(models("cursor", "save", data='{"budget":"oops"}', check=False).returncode, 0)
            self.assertEqual(models("cursor", "show").stdout, previous)
            self.assertEqual(rule.read_text(), original)
            self.assertEqual(json.loads(models("other", "role", "swarm workers").stdout)["choices"], ["inherit-parent"])

    def test_worktree_activity_and_reused_branch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            repo = root / "source repo"
            wt = root / "test tree"
            def git(where, *args):
                subprocess.run(["git", "-C", str(where), "-c", "user.name=Fixture",
                                "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                                *args], check=True, capture_output=True)
            repo.mkdir()
            git(repo, "init", "-b", "main")
            git(repo, "commit", "--allow-empty", "-m", "base")
            git(repo, "worktree", "add", "-b", "again", str(wt))
            evidence = root / "activity.tsv"
            def audit(state=None, env=None):
                args = []
                if state:
                    evidence.write_text(f"{wt}\t{state}\n")
                    args = ["--activity", str(evidence)]
                r = subprocess.run([sys.executable, str(SKILLS / "run-engineering-workflow/scripts/worktree_audit.py"),
                                    "-b", "main", *args, str(repo)], check=True, env=env, capture_output=True, text=True)
                return r.stdout.splitlines()[-1].split("\t")[-2]
            self.assertEqual(audit(), "review")
            self.assertEqual(audit("active"), "verify-recent-chat")
            self.assertEqual(audit("inactive"), "safe")
            git(repo, "worktree", "lock", str(wt))
            self.assertEqual(audit("inactive"), "hold-locked")
            git(repo, "worktree", "unlock", str(wt))
            git(wt, "commit", "--allow-empty", "-m", "new unpushed work")
            git(repo, "remote", "add", "origin", str(root / "unused remote"))
            if os.name == "posix":
                # A forge may return a historical merge that reused this branch name.
                for cli in ("origin", "gh"):
                    script = root / cli
                    payload = [{"number": 5, "status": "merged", "state": "MERGED",
                                "headRef": "again", "headRefName": "again"}]
                    script.write_text("#!/bin/sh\necho '" + json.dumps(payload) + "'\n")
                    script.chmod(0o755)
                env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"])
                self.assertEqual(audit("inactive", env), "review")
