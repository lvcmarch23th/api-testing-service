#!/usr/bin/env python3
"""
Contract lint for the Postman collection itself.

Fails the build when the suite stops being a suite: a request with no
assertions, a hardcoded host, or a missing environment variable. Runs in CI
before the slow newman job so problems surface in seconds.
"""

from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
COLLECTION = HERE / "collection.json"
ENVIRONMENT = HERE / "local.postman_environment.json"

# Variables that must exist in the environment or be defined on the collection.
DECLARED = {"baseUrl", "apiToken", "slaMs", "createdId"}


def collect_requests(node: dict) -> list[dict]:
    out: list[dict] = []
    for item in node.get("item", []):
        if "item" in item:
            out.extend(collect_requests(item))
        else:
            out.append(item)
    return out


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        collection = json.loads(COLLECTION.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"FATAL: {COLLECTION} is missing. Run build_collection.py first.")
        return 1
    except json.JSONDecodeError as exc:
        print(f"FATAL: collection.json is not valid JSON: {exc}")
        return 1

    requests = collect_requests(collection)
    if not requests:
        errors.append("collection contains no requests")
    if len(requests) < 10:
        errors.append(f"only {len(requests)} requests; a regression suite needs at least 10")

    for item in requests:
        name = item.get("name", "<unnamed>")
        events = item.get("event", [])
        test_events = [e for e in events if e.get("listen") == "test"]
        if not test_events:
            errors.append(f"{name}: has no test script")
            continue
        body = "\n".join(
            line for e in test_events for line in e["script"]["exec"]
        )
        if "pm.test(" not in body:
            errors.append(f"{name}: test script contains no pm.test assertions")
        if "pm.expect(" not in body and "pm.response.to." not in body:
            warnings.append(f"{name}: assertions may be too shallow")

        raw_url = item["request"]["url"]["raw"]
        if raw_url.startswith("http://") or raw_url.startswith("https://"):
            errors.append(f"{name}: hardcoded host in url, use {{{{baseUrl}}}}")
        if "{{baseUrl}}" not in raw_url:
            errors.append(f"{name}: url does not use {{{{baseUrl}}}}")

    if not ENVIRONMENT.exists():
        errors.append("local.postman_environment.json is missing")
    else:
        env = json.loads(ENVIRONMENT.read_text(encoding="utf-8"))
        keys = {v["key"] for v in env.get("values", [])}
        collection_keys = {v["key"] for v in collection.get("variable", [])}
        missing = DECLARED - keys - collection_keys
        if missing:
            errors.append(f"undeclared variables: {', '.join(sorted(missing))}")

    print(f"requests checked : {len(requests)}")
    for warning in warnings:
        print(f"  WARN  {warning}")
    for error in errors:
        print(f"  FAIL  {error}")

    if errors:
        print(f"\nFAILED with {len(errors)} error(s)")
        return 1

    print("\nPASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
