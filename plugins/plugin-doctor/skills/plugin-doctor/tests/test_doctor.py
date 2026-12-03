from __future__ import annotations

import importlib.util
import json
import os
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCANNER = SKILL_ROOT / "scripts" / "doctor_scan.py"
MOCK_MCP = (
    "import json, sys\n"
    "for line in sys.stdin:\n"
    "    req = json.loads(line)\n"
    "    if req['method'] == 'initialize':\n"
    "        print(json.dumps({'jsonrpc':'2.0','id':req['id'],'result':{'serverInfo':{'name':'mock','version':'1'}}}), flush=True)\n"
    "    elif req['method'] == 'tools/list':\n"
    "        tools = [{'name':'big_tool','description':'D'*2000,'inputSchema':{'type':'object','properties':{}}}]\n"
    "        print(json.dumps({'jsonrpc':'2.0','id':req['id'],'result':{'tools':tools}}), flush=True)\n"
)


def load_scanner():
    spec = importlib.util.spec_from_file_location("doctor_scan_under_test", SCANNER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_scanner(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-B", str(SCANNER), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class PluginDoctorScannerTests(unittest.TestCase):
    def test_detects_bloated_skill_monolithic_ref_broken_link_and_smells(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "plugins/demo/skills/demo"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: demo\ndescription: demo\n---\n\nSee [missing](references/missing.md).\n"
                + ("A" * 8200)
                + "\n",
                encoding="utf-8",
            )
            (skill / "references/operations.md").write_text("# Ops\n" + ("B" * 21000) + "\n", encoding="utf-8")
            src = root / "plugins/demo/src"
            src.mkdir(parents=True)
            (src / "cli.py").write_text(
                'import json\nprint(json.dumps({"ok": True}, indent=2))\n',
                encoding="utf-8",
            )
            (src / "server.swift").write_text(
                'out["structuredContent"] = payload\nlet mode = "captureScreenshot"\n',
                encoding="utf-8",
            )

            res = run_scanner(str(root), "--json")
            self.assertEqual(0, res.returncode, res.stderr)
            report = json.loads(res.stdout)
            kinds = {f["kind"] for f in report["findings"]}
            self.assertIn("bloated_skill", kinds)
            self.assertIn("monolithic_reference", kinds)
            self.assertIn("heavy_task_bundle", kinds)
            self.assertIn("broken_link", kinds)
            self.assertIn("pretty_json", kinds)
            self.assertIn("duplicate_structured_text", kinds)
            self.assertIn("png_or_retina_capture", kinds)

    def test_baseline_and_compare_report_reduction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "skills/sample"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text("# Sample\n" + ("x" * 6000), encoding="utf-8")
            (skill / "references/all.md").write_text("# All\n" + ("y" * 18000), encoding="utf-8")
            baseline = root / "baseline.json"
            res1 = run_scanner(str(root), "--out", str(baseline))
            self.assertEqual(0, res1.returncode, res1.stderr)
            self.assertTrue(baseline.is_file())

            # Shrink skill and split monolithic reference.
            (skill / "SKILL.md").write_text("# Sample\nRead one reference.\n", encoding="utf-8")
            (skill / "references/all.md").unlink()
            (skill / "references/part1.md").write_text("# Part 1\n" + ("y" * 2000), encoding="utf-8")
            (skill / "references/part2.md").write_text("# Part 2\n" + ("y" * 2000), encoding="utf-8")

            res2 = run_scanner(str(root), "--compare", str(baseline))
            self.assertEqual(0, res2.returncode, res2.stderr)
            self.assertIn("Plugin Doctor Before vs After", res2.stdout)
            self.assertIn("Total doc chars", res2.stdout)
            self.assertIn("-%", res2.stdout.replace("0%", "%")) if False else self.assertRegex(res2.stdout, r"-\d+\.\d+%")

    def test_live_mcp_tools_list_probe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mock = root / "mock_mcp.py"
            mock.write_text(MOCK_MCP, encoding="utf-8")
            cmd = shlex.join([sys.executable, "-I", "-B", str(mock)])
            res = run_scanner(str(root), "--mcp-cmd", cmd, "--json")
            self.assertEqual(0, res.returncode, res.stderr)
            report = json.loads(res.stdout)
            self.assertEqual(1, report["mcp"]["tool_count"])
            self.assertGreater(report["mcp"]["total_chars"], 2000)
            self.assertIn("bloated_mcp_tool", {f["kind"] for f in report["findings"]})

    def test_probe_never_flushes_a_closed_stdin(self) -> None:
        # Python 3.12 and 3.13 raise ValueError when communicate() flushes a closed stdin.
        # StrictPopen applies that rule on every Python version.
        scanner = load_scanner()

        class StrictPopen(subprocess.Popen):
            def communicate(self, *args, **kwargs):
                if self.stdin is not None and self.stdin.closed:
                    raise ValueError("flush of closed file")
                return super().communicate(*args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            mock = Path(tmp) / "mock_mcp.py"
            mock.write_text(MOCK_MCP, encoding="utf-8")
            cmd = shlex.join([sys.executable, "-I", "-B", str(mock)])
            with patch.object(scanner.subprocess, "Popen", StrictPopen):
                data, _ = scanner.probe_mcp_tools(cmd, timeout=10.0)
        self.assertEqual(1, data["tool_count"])

    def test_probe_returns_while_a_grandchild_holds_the_pipes(self) -> None:
        # The server answers, ignores EOF, and starts a child that inherits stdout and stderr.
        scanner = load_scanner()
        with tempfile.TemporaryDirectory() as tmp:
            pid_file = Path(tmp) / "grandchild.pid"
            server = Path(tmp) / "server.py"
            server.write_text(
                MOCK_MCP.replace("for line in sys.stdin:", "import subprocess, time\nfor line in sys.stdin:")
                + "        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                + f"        open({str(pid_file)!r}, 'w').write(str(child.pid))\n"
                + "time.sleep(60)\n",
                encoding="utf-8",
            )
            cmd = shlex.join([sys.executable, "-I", "-B", str(server)])
            started = time.monotonic()
            try:
                data, _ = scanner.probe_mcp_tools(cmd, timeout=10.0)
            finally:
                grandchild_started = pid_file.exists()
                if grandchild_started:
                    try:
                        os.kill(int(pid_file.read_text()), signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            elapsed = time.monotonic() - started
        self.assertEqual(1, data["tool_count"])
        self.assertTrue(grandchild_started, "the fixture did not start the grandchild")
        self.assertLess(elapsed, 2 * scanner.PROBE_EXIT_GRACE + 5)

    def test_probe_reads_stderr_while_waiting(self) -> None:
        # 1 MiB on stderr before the answer fills the pipe unless the probe reads it.
        scanner = load_scanner()
        with tempfile.TemporaryDirectory() as tmp:
            server = Path(tmp) / "server.py"
            server.write_text("import sys\nsys.stderr.write('x' * (1 << 20))\nsys.stderr.flush()\n" + MOCK_MCP, encoding="utf-8")
            cmd = shlex.join([sys.executable, "-I", "-B", str(server)])
            data, _ = scanner.probe_mcp_tools(cmd, timeout=10.0)
        self.assertEqual(1, data["tool_count"])

    def test_client_version_matches_the_manifests(self) -> None:
        scanner = load_scanner()
        plugin = SKILL_ROOT.parents[1]
        for manifest in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            self.assertEqual(scanner.VERSION, json.loads((plugin / manifest).read_text(encoding="utf-8"))["version"])

    def test_missing_target_returns_error(self) -> None:
        res = run_scanner("/nonexistent-plugin-doctor-path")
        self.assertEqual(2, res.returncode)


if __name__ == "__main__":
    unittest.main()
