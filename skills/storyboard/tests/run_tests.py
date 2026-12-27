#!/usr/bin/env python3
"""Test the storyboard validator against valid, broken, and warning-only boards.

Run:  python tests/run_tests.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
VALIDATOR = SKILL / "scripts" / "validate_storyboard.py"


def shot(i, start, end, stype="wide", text="", vo="", camera="static", transition="cut"):
    return {
        "id": i,
        "start_s": start,
        "end_s": end,
        "shot_type": stype,
        "subject": "subject",
        "action": "action",
        "camera": camera,
        "transition": transition,
        "on_screen_text": text,
        "vo": vo,
        "notes": "",
    }


def board(shots, duration, fmt="9:16"):
    return {
        "project": {
            "title": "Test board",
            "format": fmt,
            "fps": 30,
            "duration_s": duration,
            "audience": "test",
            "tone": "test",
            "takeaway": "test",
        },
        "shots": shots,
    }


def run(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(data, fh)
        path = fh.name
    proc = subprocess.run(
        [sys.executable, "-I", str(VALIDATOR), path, "--json"],
        capture_output=True, text=True,
    )
    Path(path).unlink(missing_ok=True)
    return proc.returncode, json.loads(proc.stdout) if proc.stdout.strip() else {}


CASES = []

CASES.append((
    "clean board passes",
    board([shot(1, 0, 2), shot(2, 2, 6), shot(3, 6, 10)], 10),
    0,
    None,
))

CASES.append((
    "gap between shots is rejected",
    board([shot(1, 0, 2), shot(2, 2.5, 10)], 10),
    1,
    "must be contiguous",
))

CASES.append((
    "caption longer than 42 chars is rejected",
    board([shot(1, 0, 2, text="x" * 43), shot(2, 2, 10)], 10),
    1,
    "max 42",
))

CASES.append((
    "hook ending after 2s is rejected",
    board([shot(1, 0, 2.6), shot(2, 2.6, 10)], 10),
    1,
    "hook must land",
))

CASES.append((
    "VO over 3.2 words per second is rejected",
    board([shot(1, 0, 2), shot(2, 2, 3, vo="one two three four five six")], 3),
    1,
    "exceeds",
))

CASES.append((
    "three identical shot types warn but pass",
    board([shot(1, 0, 2), shot(2, 2, 5), shot(3, 5, 8)], 8),
    0,
    "three wide shots",
))

CASES.append((
    "duration mismatch is rejected",
    board([shot(1, 0, 2), shot(2, 2, 8)], 10),
    1,
    "project.duration_s",
))

CASES.append((
    "unknown camera is rejected",
    board([shot(1, 0, 2, camera="zoom"), shot(2, 2, 8)], 8),
    1,
    "camera 'zoom'",
))


def main():
    failures = 0
    for name, data, expected_code, expected_text in CASES:
        code, report = run(data)
        haystack = json.dumps(report, ensure_ascii=False)
        ok = code == expected_code and (expected_text is None or expected_text in haystack)
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            failures += 1
            print(f"      expected exit {expected_code} containing {expected_text!r}")
            print(f"      got exit {code}: {haystack[:400]}")
    print(f"\n{len(CASES) - failures}/{len(CASES)} passed")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
