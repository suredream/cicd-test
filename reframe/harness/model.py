"""Strict JSON frontmatter (a YAML subset) with Markdown as authority."""
import hashlib
import json
import os
import tempfile
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((ROOT / "contracts/message-v1.json").read_text())
NOW = "2026-12-29T17:00:00+00:00"

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def mid(n):
    return "m-" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"reframe/skill-registry/{n}"))

def timestamp():
    return max(datetime.now(timezone.utc),datetime.fromisoformat(NOW)).isoformat()

def atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(text)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def write_json(path, data):
    atomic(path, json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n")

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def encode(meta, body=""):
    return "---\n" + json.dumps(meta, indent=2, ensure_ascii=False, sort_keys=True) + "\n---\n" + body

def decode(raw):
    if not raw.startswith("---\n"):
        raise ValueError("missing frontmatter")
    parts = raw.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("unclosed frontmatter")
    try:
        meta = json.loads(parts[0][4:])
    except json.JSONDecodeError as e:
        raise ValueError("harness requires JSON-in-YAML frontmatter; no coercion") from e
    if not isinstance(meta, dict):
        raise ValueError("metadata must be object")
    return meta, parts[1]

def validate(m):
    for key in CONTRACT["required"]:
        if key not in m:
            raise ValueError(f"missing {key}")
    if m["schema_version"] != 1:
        raise ValueError("unsupported schema")
    if not isinstance(m["id"], str) or not m["id"].startswith("m-"):
        raise ValueError("invalid message id")
    uuid.UUID(m["id"][2:])
    if not isinstance(m["title"], str) or not m["title"].strip():
        raise ValueError("empty title")
    for key, allowed in [("type","types"),("status","statuses"),("attention","attention")]:
        if m[key] not in CONTRACT[allowed]:
            raise ValueError(f"invalid {key}")
    if not isinstance(m["tags"], list) or not all(isinstance(t,str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",t) for t in m["tags"]) or len(set(m["tags"])) != len(m["tags"]):
        raise ValueError("invalid tags")
    for field in ("created_at", "updated_at"):
        if datetime.fromisoformat(m[field]).tzinfo is None:
            raise ValueError("timezone required")
    if not isinstance(m["source"], dict) or m["source"].get("type") not in ("human","skill","mcp","automation","import"):
        raise ValueError("invalid source")
    if not isinstance(m["relations"], list):
        raise ValueError("invalid relations")
    for r in m["relations"]:
        if not isinstance(r,dict) or not r.get("target") or r["target"] == m["id"] or r.get("type") not in ("derived_from","result_of","reviews","supersedes","depends_on","references"):
            raise ValueError("invalid relation")
    c = m["closure_contract"]
    if m["type"] == "task":
        if not isinstance(c,dict) or not isinstance(c.get("expected_outcome"),str) or not c["expected_outcome"].strip() or not isinstance(c.get("acceptance_checks"),list) or not c["acceptance_checks"] or not all(isinstance(x,str) and x.strip() for x in c["acceptance_checks"]) or len(set(c["acceptance_checks"])) != len(c["acceptance_checks"]):
            raise ValueError("invalid task closure contract")
    p = m.get("priority",50)
    if type(p) is not int or not 0 <= p <= 100:
        raise ValueError("invalid priority")
    if m["goal"] is not None and (not isinstance(m["goal"],str) or not m["goal"].strip()):
        raise ValueError("invalid goal")
    if datetime.fromisoformat(m["updated_at"]) < datetime.fromisoformat(m["created_at"]):
        raise ValueError("updated_at precedes created_at")
    return m

def read_message(path):
    raw = path.read_text(encoding="utf-8")
    m, body = decode(raw)
    validate(m)
    if path.stem != m["id"]:
        raise ValueError("filename and id differ")
    return m, body, digest(raw)

def write_message(path,m,body):
    validate(m)
    if path.stem != m["id"]:
        raise ValueError("filename and id differ")
    atomic(path,encode(m,body))
