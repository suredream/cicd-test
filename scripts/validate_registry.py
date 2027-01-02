#!/usr/bin/env python3
"""Validate the Personal Skill Registry using only the Python standard library."""

from __future__ import annotations

import json
import re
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
ALLOWED_AGENTS = {"chatgpt", "copilot", "devin", "microsoft-copilot"}
COMMAND_PATTERN = re.compile(r"/[a-z][a-z0-9-]*\Z")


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

    router = data.get("router_commands", {})
    if not isinstance(router, dict) or any(
        not isinstance(key, str) or not COMMAND_PATTERN.fullmatch(key)
        or not isinstance(value, str) or not value.strip()
        for key, value in router.items()
    ):
        fail("invalid router_commands")
    aliases = data.get("agent_aliases", {})
    if not isinstance(aliases, dict) or any(
        not isinstance(key, str) or key in ALLOWED_AGENTS
        or not isinstance(value, str) or value not in ALLOWED_AGENTS
        for key, value in aliases.items()
    ):
        fail("invalid agent_aliases")
    commands = set(router)
    trigger_refs = []
    seen: set[str] = set()
    seen_names: set[str] = set()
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
        name = item["name"]
        if not isinstance(name, str) or not name.strip() or name.strip().casefold() in seen_names:
            fail(f"{skill_id} has missing or duplicate name")
        seen_names.add(name.strip().casefold())
        description = item.get("description")
        if not isinstance(description, str) or not description.strip():
            fail(f"{skill_id} missing description for /auto")
        triggers = item.get("triggers", {})
        if not isinstance(triggers, dict):
            fail(f"{skill_id} has invalid triggers")
        for key in ("commands", "after"):
            values = triggers.get(key, [])
            if not isinstance(values, list) or any(
                not isinstance(value, str) or not COMMAND_PATTERN.fullmatch(value)
                for value in values
            ):
                fail(f"{skill_id} has invalid {key} triggers")
            if key == "commands":
                for command in values:
                    if command in commands:
                        fail(f"duplicate command: {command}")
                    commands.add(command)
            else:
                trigger_refs.extend((skill_id, value) for value in values)

        if item["status"] not in ALLOWED_STATUSES:
            fail(f"{skill_id} has invalid status: {item['status']}")
        agents = item["supported_agents"]
        if not isinstance(agents, list) or not agents or not set(agents) <= ALLOWED_AGENTS:
            fail(f"{skill_id} has invalid supported_agents")

        rel = item["path"]
        if not isinstance(rel, str):
            fail(f"{skill_id} has invalid path")
        rel_path = Path(rel)
        path = ROOT / rel_path
        if (rel_path.is_absolute() or ".." in rel_path.parts or
            rel != f"skills/{skill_id}/SKILL.md" or
            not path.resolve().is_relative_to(ROOT.resolve())):
            fail(f"{skill_id} has invalid canonical path: {rel}")
        if not path.is_file():
            fail(f"{skill_id} points to missing file: {item['path']}")
        content = path.read_text(encoding="utf-8")
        if not content.startswith("# "):
            fail(f"{skill_id} SKILL.md must start with a level-one heading")
        for heading in REQUIRED_HEADINGS[1:]:
            if heading not in content:
                fail(f"{skill_id} missing heading: {heading}")

    for skill_id, ref in trigger_refs:
        if ref not in commands:
            fail(f"{skill_id} references unknown after command: {ref}")
    print(f"Registry valid: {len(skills)} skill(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
