#!/usr/bin/env python3
"""Validate the Personal Skill Registry using only the Python standard library."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry.yaml"

REQUIRED_HEADINGS = (
    "# ",
    "## Purpose and scope",
    "## Trigger conditions",
    "## Inputs",
    "## Outputs",
    "## Workflow",
    "## Tools and dependencies",
    "## State and memory",
    "## Validation and acceptance",
    "## Failure and termination",
    "## Human review",
)
ALLOWED_STATUSES = {"experimental", "active", "deprecated", "archived"}
ALLOWED_AGENTS = {"chatgpt", "copilot", "devin"}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    if not REGISTRY.is_file():
        fail("registry.yaml is missing")

    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"registry.yaml must contain valid YAML-compatible JSON: {exc}")

    if data.get("schema_version") != 1:
        fail("schema_version must be 1")

    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        fail("skills must be a non-empty list")

    seen: set[str] = set()
    for item in skills:
        if not isinstance(item, dict):
            fail("each skill entry must be an object")

        required = {"id", "name", "version", "status", "path", "supported_agents", "test_command"}
        missing = required - item.keys()
        if missing:
            fail(f"{item.get('id', '<unknown>')} missing fields: {sorted(missing)}")

        skill_id = item["id"]
        if not isinstance(skill_id, str) or not skill_id:
            fail("skill id must be a non-empty string")
        if skill_id in seen:
            fail(f"duplicate skill id: {skill_id}")
        seen.add(skill_id)

        if item["status"] not in ALLOWED_STATUSES:
            fail(f"{skill_id} has invalid status: {item['status']}")
        agents = item["supported_agents"]
        if not isinstance(agents, list) or not agents or not set(agents) <= ALLOWED_AGENTS:
            fail(f"{skill_id} has invalid supported_agents")

        path = ROOT / item["path"]
        if not path.is_file():
            fail(f"{skill_id} points to missing file: {item['path']}")
        content = path.read_text(encoding="utf-8")
        if not content.startswith("# "):
            fail(f"{skill_id} SKILL.md must start with a level-one heading")
        for heading in REQUIRED_HEADINGS[1:]:
            if heading not in content:
                fail(f"{skill_id} missing heading: {heading}")

    print(f"Registry valid: {len(skills)} skill(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
