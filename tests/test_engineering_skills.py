"""Check discovery and shared handoff dependencies, not LLM behavior."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = {
    "architecture-design": "A",
    "architecture-critic": "B",
    "validation-design": "C",
    "engineering-retro": "D",
}


class EngineeringSkillsTests(unittest.TestCase):
    def setUp(self):
        registry = json.loads((ROOT / "registry.yaml").read_text(encoding="utf-8"))
        self.skills = {entry["id"]: entry for entry in registry["skills"]}
        self.guide = ROOT / "docs/engineering-workflow.md"
        self.guide_text = self.guide.read_text(encoding="utf-8")

    def test_discovery_and_canonical_paths(self):
        for skill_id in IDS:
            with self.subTest(skill=skill_id):
                skill = self.skills[skill_id]
                self.assertEqual(skill["path"], f"skills/{skill_id}/SKILL.md")
                self.assertTrue({"chatgpt", "copilot", "devin"} <= set(skill["supported_agents"]))
                self.assertTrue((ROOT / skill["path"]).is_file())
        self.assertIn("retell-interviewer", self.skills)

    def test_shared_guide_and_trials_resolve(self):
        for skill_id, case in IDS.items():
            with self.subTest(skill=skill_id):
                path = ROOT / self.skills[skill_id]["path"]
                content = path.read_text(encoding="utf-8")
                relative_links = re.findall(r"\]\(([^)]+\.md)\)", content)
                self.assertIn(self.guide.resolve(), [(path.parent / link).resolve() for link in relative_links])
                self.assertRegex(content, rf"scenario {case}\b")

    def test_guide_content_when_decrypted(self):
        # A normal CI clone has protected ciphertext. The existing plaintext
        # assertions remain mandatory when the authorized guide is available.
        if self.guide_text.startswith("ENC1:"):
            self.skipTest("Protected guide is encrypted; run with authorized decrypted checkout")
        for skill_id, case in IDS.items():
            with self.subTest(skill=skill_id):
                self.assertIn(f"### {case} — {skill_id}", self.guide_text)
                self.assertIn(f"../{self.skills[skill_id]['path']}", self.guide_text)


if __name__ == "__main__":
    unittest.main()
