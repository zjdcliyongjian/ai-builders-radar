#!/usr/bin/env python3
"""Filter delivered URLs and commit successful AI Builders Radar runs."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}
HOST_ALIASES = {"twitter.com": "x.com", "www.twitter.com": "x.com", "www.x.com": "x.com"}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def canonical_url(url: str) -> str:
    parts = urlsplit(url.strip())
    host = HOST_ALIASES.get(parts.netloc.lower(), parts.netloc.lower())
    path = parts.path.rstrip("/") or "/"
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_KEYS]
    return urlunsplit((parts.scheme.lower(), host, path, urlencode(sorted(query)), ""))


def url_key(url: str) -> str:
    return hashlib.sha256(canonical_url(url).encode("utf-8")).hexdigest()


def read_json(path: Path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    temp.replace(path)


def load_items(path: Path) -> list[dict]:
    data = read_json(path, [])
    if not isinstance(data, list):
        raise ValueError("input must be a JSON array")
    for index, item in enumerate(data):
        if not isinstance(item, dict) or not item.get("url"):
            raise ValueError(f"item {index} must be an object with url")
    return data


def prune(seen: dict, days: int) -> dict:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    result = {}
    for key, value in seen.items():
        try:
            stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            continue
        if stamp >= cutoff:
            result[key] = value
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("filter", "commit", "status"))
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--retention-days", type=int, default=45)
    parser.add_argument("--run-at", default=None)
    args = parser.parse_args()

    state = read_json(args.state, {"version": 1, "last_successful_run": None, "seen": {}})
    state["seen"] = prune(state.get("seen", {}), args.retention_days)

    if args.command == "status":
        print(json.dumps({"last_successful_run": state.get("last_successful_run"), "seen_count": len(state["seen"])}, ensure_ascii=False, indent=2))
        return 0

    if not args.input:
        parser.error("--input is required for filter and commit")
    items = load_items(args.input)

    if args.command == "filter":
        fresh = [item for item in items if url_key(item["url"]) not in state["seen"]]
        if args.output:
            write_json(args.output, fresh)
        else:
            print(json.dumps(fresh, ensure_ascii=False, indent=2))
        return 0

    run_at = args.run_at or now_iso()
    for item in items:
        state["seen"][url_key(item["url"])] = run_at
    state["last_successful_run"] = run_at
    state["updated_at"] = now_iso()
    write_json(args.state, state)
    print(json.dumps({"ok": True, "committed": len(items), "last_successful_run": run_at}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


