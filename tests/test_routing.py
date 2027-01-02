"""Static contract checks; actual agent discovery and writes require live trials."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "/grill": "grill",
    "/retro": "engineering-retro",
    "/handoff": "handoff",
    "/log": "session-logger",
}
ENTRY_POINTS = [
    "AGENTS.md",
    "adapters/microsoft-copilot/instruction.md",
    "adapters/chatgpt/instruction.md",
]


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "registry.yaml").read_text(encoding="utf-8"))
        self.skills = {entry["id"]: entry for entry in self.data["skills"]}

    def test_exact_command_surface(self):
        self.assertEqual(set(self.data["router_commands"]), {"/use", "/auto"})
        routes = {
            command: item["id"]
            for item in self.data["skills"]
            for command in item.get("triggers", {}).get("commands", [])
        }
        self.assertEqual(routes, EXPECTED)
        self.assertEqual(self.skills["session-logger"]["triggers"]["after"], ["/retro"])

    def test_entry_points_match_registry(self):
        for filename in ENTRY_POINTS:
            content = (ROOT / filename).read_text(encoding="utf-8")
            for cmd, skill_id in EXPECTED.items():
                with self.subTest(filename=filename, cmd=cmd):
                    self.assertIn(cmd, content)
                    self.assertIn(self.skills[skill_id]["path"], content)
            for cmd in self.data["router_commands"]:
                self.assertIn(cmd, content)
            self.assertIn("read-only", content)
            self.assertIn("no file was created", content)
            self.assertIn("not a Markdown fallback", content)

    def test_agent_compatibility(self):
        self.assertEqual(self.data["agent_aliases"], {"codex": "chatgpt", "github-copilot": "copilot"})
        self.assertNotIn("microsoft-copilot", self.skills["session-logger"]["supported_agents"])
        for id in ("grill", "handoff", "engineering-retro"):
            self.assertIn("microsoft-copilot", self.skills[id]["supported_agents"])

    def test_microsoft_copilot_log_blocked(self):
        adapter = (ROOT / ENTRY_POINTS[1]).read_text(encoding="utf-8")
        self.assertIn("OneDrive", adapter)
        self.assertIn("/log` is unavailable", adapter)
        self.assertIn("Do not auto-log", adapter)

    def test_handoff_markdown_default(self):
        content = (ROOT / self.skills["handoff"]["path"]).read_text(encoding="utf-8")
        self.assertIn("Default: one Markdown file", content)
        self.assertIn("inline", content)
        self.assertIn("do not send, push", content)

    def test_logger_exclusively_issue(self):
        content = (ROOT / self.skills["session-logger"]["path"]).read_text(encoding="utf-8")
        self.assertIn("No file-output fallback", content)
        self.assertIn("/log close", content)
        self.assertIn("/log #<number>", content)
        self.assertIn("omit duplicates", content)

    def run_mutation(self, mutation, error):
        with tempfile.TemporaryDirectory() as temp:
            tree = Path(temp)
            shutil.copytree(ROOT / "skills", tree / "skills")
            (tree / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/validate_registry.py", tree / "scripts")
            mutation(self.data)
            (tree / "registry.yaml").write_text(json.dumps(self.data), encoding="utf-8")
            process = subprocess.run(
                [sys.executable, str(tree / "scripts/validate_registry.py")],
                capture_output=True, text=True,
            )
            self.assertNotEqual(process.returncode, 0)
            self.assertIn(error, process.stderr)

    def test_validator_rejects_duplicate_route(self):
        self.run_mutation(lambda data: data["router_commands"].update({"/log": "duplicate"}), "duplicate command")

    def test_validator_rejects_invalid_path(self):
        self.run_mutation(lambda data: data["skills"][0].update(path="../SKILL.md"), "invalid canonical path")

    def test_validator_rejects_stale_trigger(self):
        self.run_mutation(lambda data: data["skills"][-1].update(triggers={"commands": ["/handoff"], "after": ["/plan"]}), "unknown after command")


if __name__ == "__main__":
    unittest.main()
