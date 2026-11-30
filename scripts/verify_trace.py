#!/usr/bin/env python3
"""Verify the audit JSONL hash chain without trusting Night Porter's runtime."""

import argparse
import hashlib
import json
from pathlib import Path


def verify(path: Path) -> int:
    previous = "0" * 64
    count = 0
    for line_number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        claimed = item.pop("hash")
        if item["previous_hash"] != previous:
            raise SystemExit(f"line {line_number}: previous_hash mismatch")
        canonical = json.dumps(item, sort_keys=True, separators=(",", ":"))
        actual = hashlib.sha256(canonical.encode()).hexdigest()
        if actual != claimed:
            raise SystemExit(f"line {line_number}: hash mismatch")
        previous = claimed
        count += 1
    print(f"PASS: {count} linked audit entries")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    verify(args.path)

