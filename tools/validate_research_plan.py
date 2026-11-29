"""Validate the version 1 Repo Autopilot research manifest without network access."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, limit):
    return isinstance(value, str) and bool(value.strip()) and len(value.encode("utf-16-le")) // 2 <= limit


def validate(manifest, root):
    require(isinstance(manifest, dict) and type(manifest.get("version")) is int
            and manifest["version"] == 1, "Expected manifest version 1")
    groups = manifest.get("groups")
    require(isinstance(groups, list) and 1 <= len(groups) <= 12, "Invalid groups")
    ids, prs = set(), set()
    for group in groups:
        require(isinstance(group, dict) and text(group.get("title"), 120), "Invalid group")
        source = group.get("source")
        require(isinstance(source, str) and len(source) <= 160
                and re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\.md", source, re.I)
                and not any(p in (".", "..") for p in source.split("/")), "Invalid source path")
        path = (root / source).resolve()
        require(path.is_relative_to(root.resolve()) and path.is_file(), f"Missing or unsafe source: {source}")
        items = group.get("items")
        require(isinstance(items, list) and bool(items), "Empty milestone group")
        for item in items:
            require(isinstance(item, dict) and text(item.get("id"), 100)
                    and text(item.get("label"), 1200), "Invalid milestone")
            ident = item["id"]
            require(ident not in ids and len(ids) < 120, f"Duplicate ID or milestone limit: {ident}")
            ids.add(ident)
            require("pr" in item, f"Missing PR field: {ident}")
            pr = item["pr"]
            if pr is not None:
                require(type(pr) is int and 1 <= pr <= 9007199254740991, f"Invalid PR: {ident}")
                prs.add(pr)
                require(len(prs) <= 24, "Too many distinct PR references")
    return len(ids)


if __name__ == "__main__":
    raw = (ROOT / "research-plan.json").read_bytes()
    require(1 <= len(raw) <= 65536, "Invalid manifest byte length")
    count = validate(json.loads(raw.decode("utf-8")), ROOT)
    print(f"Research plan validated: {count} milestones")
