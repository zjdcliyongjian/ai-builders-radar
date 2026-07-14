#!/usr/bin/env python3
"""Validate or print the collection plan for sources.json using only stdlib."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "references" / "sources.json"


def load(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def valid_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_handles: set[str] = set()

    for section in ("official_sources", "media_sources"):
        rows = data.get(section)
        if not isinstance(rows, list):
            errors.append(f"{section} must be an array")
            continue
        for index, row in enumerate(rows):
            prefix = f"{section}[{index}]"
            source_id = row.get("id")
            if not source_id:
                errors.append(f"{prefix}.id is required")
            elif source_id in seen_ids:
                errors.append(f"duplicate id: {source_id}")
            else:
                seen_ids.add(source_id)
            if not row.get("name"):
                errors.append(f"{prefix}.name is required")
            if not valid_url(str(row.get("url", ""))):
                errors.append(f"{prefix}.url is invalid")
            if row.get("feed_url") and not valid_url(str(row["feed_url"])):
                errors.append(f"{prefix}.feed_url is invalid")
            weight = row.get("weight")
            if not isinstance(weight, int) or not 0 <= weight <= 100:
                errors.append(f"{prefix}.weight must be an integer from 0 to 100")

    builders = data.get("builders")
    if not isinstance(builders, list):
        errors.append("builders must be an array")
    else:
        for index, builder in enumerate(builders):
            prefix = f"builders[{index}]"
            if not builder.get("name"):
                errors.append(f"{prefix}.name is required")
            handle = str(builder.get("handle", "")).lstrip("@").strip()
            if not handle:
                errors.append(f"{prefix}.handle is required")
            elif handle.lower() in seen_handles:
                errors.append(f"duplicate builder handle: {handle}")
            else:
                seen_handles.add(handle.lower())
            if builder.get("priority") not in {"core", "watch"}:
                errors.append(f"{prefix}.priority must be core or watch")

    podcasts = data.get("podcasts")
    if not isinstance(podcasts, list):
        errors.append("podcasts must be an array")
    else:
        for index, podcast in enumerate(podcasts):
            if not podcast.get("name") or not valid_url(str(podcast.get("url", ""))):
                errors.append(f"podcasts[{index}] requires name and valid url")

    return errors


def plan(data: dict) -> dict:
    official = data.get("official_sources", [])
    return {
        "version": data.get("version"),
        "updated": data.get("updated"),
        "counts": {
            "official": len(official),
            "builders": len(data.get("builders", [])),
            "media": len(data.get("media_sources", [])),
            "podcasts": len(data.get("podcasts", [])),
        },
        "rss": [
            {"id": item["id"], "name": item["name"], "feed_url": item["feed_url"]}
            for item in official if item.get("feed_url")
        ],
        "web": [
            {"id": item["id"], "name": item["name"], "url": item["url"], "query": item.get("query")}
            for item in official if item.get("mode") == "web"
        ],
        "builders": [
            {"name": item["name"], "handle": item["handle"], "priority": item["priority"]}
            for item in data.get("builders", [])
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "plan"))
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    data = load(args.manifest)
    errors = validate(data)
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False, indent=2))
        return 1
    if args.command == "validate":
        print(json.dumps({"ok": True, "counts": plan(data)["counts"]}, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(plan(data), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
