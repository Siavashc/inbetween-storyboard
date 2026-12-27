#!/usr/bin/env python3
"""Validate a storyboard.json against the Inbetween storyboard schema.

Usage:
    python validate_storyboard.py storyboard.json [--json]

Exit codes: 0 valid (warnings allowed), 1 invalid, 2 unreadable input.
"""

import json
import sys

SHOT_TYPES = {
    "wide", "medium", "close", "macro", "over_shoulder",
    "top_down", "pov", "insert", "graphic",
}
CAMERAS = {
    "static", "push_in", "pull_out", "pan_left", "pan_right",
    "tilt_up", "tilt_down", "orbit", "handheld", "whip",
}
TRANSITIONS = {"cut", "match_cut", "whip_pan", "dissolve", "flash", "none"}
FORMATS = {"9:16", "16:9", "1:1"}

MIN_SHOT = 0.6
MAX_SHOT = 8.0
HOOK_MAX_END = 2.0
CAPTION_LINE = 42
CAPTION_LINES = 2
CAPTION_MIN_SHOWN = 1.2
WORDS_PER_SEC = 3.2
EPS = 0.051  # timing tolerance in seconds


def fail(errors, msg):
    errors.append(msg)


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: validate_storyboard.py storyboard.json [--json]")
        return 2

    try:
        with open(args[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as exc:  # noqa: BLE001 - report any read/parse failure
        print(f"cannot read {args[0]}: {exc}")
        return 2

    errors, warnings = [], []
    project = data.get("project") or {}
    shots = data.get("shots")

    for key in ("title", "format", "duration_s", "audience", "tone", "takeaway"):
        if key not in project or project[key] in ("", None):
            fail(errors, f"project.{key} is missing")

    if project.get("format") not in FORMATS:
        fail(errors, f"project.format must be one of {sorted(FORMATS)}")

    fps = project.get("fps", 30)
    if not isinstance(fps, (int, float)) or fps <= 0:
        fail(errors, "project.fps must be a positive number")

    duration = project.get("duration_s")
    if not isinstance(duration, (int, float)) or duration <= 0:
        fail(errors, "project.duration_s must be a positive number")
        duration = None

    if not isinstance(shots, list) or not shots:
        fail(errors, "shots must be a non-empty list")
        shots = []

    expected_start = 0.0
    total_words = 0
    caption_shots = 0
    types_in_row = []

    for index, shot in enumerate(shots, start=1):
        where = f"shot {index}"
        if not isinstance(shot, dict):
            fail(errors, f"{where} is not an object")
            continue

        sid = shot.get("id")
        if sid != index:
            fail(errors, f"{where}: id must be {index}, found {sid!r}")

        start = shot.get("start_s")
        end = shot.get("end_s")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            fail(errors, f"{where}: start_s and end_s must be numbers")
            continue
        if end <= start:
            fail(errors, f"{where}: end_s ({end}) must be greater than start_s ({start})")
        if abs(start - expected_start) > EPS:
            fail(errors, f"{where}: starts at {start}, expected {round(expected_start, 3)} "
                         f"(shots must be contiguous)")
        expected_start = end

        length = end - start
        if length < MIN_SHOT - 1e-9:
            fail(errors, f"{where}: {length:.2f}s is shorter than {MIN_SHOT}s")
        if length > MAX_SHOT + 1e-9:
            fail(errors, f"{where}: {length:.2f}s is longer than {MAX_SHOT}s")

        stype = shot.get("shot_type")
        if stype not in SHOT_TYPES:
            fail(errors, f"{where}: shot_type {stype!r} is not one of {sorted(SHOT_TYPES)}")
        camera = shot.get("camera")
        if camera not in CAMERAS:
            fail(errors, f"{where}: camera {camera!r} is not one of {sorted(CAMERAS)}")
        transition = shot.get("transition")
        if transition not in TRANSITIONS:
            fail(errors, f"{where}: transition {transition!r} is not one of {sorted(TRANSITIONS)}")

        for field in ("subject", "action"):
            if not str(shot.get(field, "")).strip():
                fail(errors, f"{where}: {field} is empty")

        text = str(shot.get("on_screen_text", "") or "")
        if text.strip():
            caption_shots += 1
            lines = text.split("\n")
            if len(lines) > CAPTION_LINES:
                fail(errors, f"{where}: caption has {len(lines)} lines, max {CAPTION_LINES}")
            for line in lines:
                if len(line) > CAPTION_LINE:
                    fail(errors, f"{where}: caption line is {len(line)} chars, max {CAPTION_LINE}: {line!r}")
            if length < CAPTION_MIN_SHOWN - 1e-9:
                fail(errors, f"{where}: caption shown {length:.2f}s, needs at least {CAPTION_MIN_SHOWN}s")

        vo = str(shot.get("vo", "") or "")
        words = len(vo.split())
        total_words += words
        if words and words > length * WORDS_PER_SEC + 0.5:
            fail(errors, f"{where}: {words} words in {length:.2f}s exceeds "
                         f"{WORDS_PER_SEC} words/s ({length * WORDS_PER_SEC:.1f} words)")

        types_in_row.append(stype)
        if len(types_in_row) >= 3 and len(set(types_in_row[-3:])) == 1:
            warnings.append(f"{where}: three {stype} shots in a row")

    if shots and isinstance(shots[0], dict):
        first_end = shots[0].get("end_s")
        if isinstance(first_end, (int, float)) and first_end > HOOK_MAX_END + 1e-9:
            fail(errors, f"shot 1 ends at {first_end}s; the hook must land by {HOOK_MAX_END}s")

    if duration is not None and isinstance(expected_start, (int, float)):
        if abs(expected_start - duration) > EPS:
            fail(errors, f"shots end at {round(expected_start, 3)}s but project.duration_s is {duration}")

    report = {
        "valid": not errors,
        "title": project.get("title"),
        "format": project.get("format"),
        "duration_s": duration,
        "shots": len(shots),
        "caption_shots": caption_shots,
        "vo_words": total_words,
        "errors": errors,
        "warnings": warnings,
    }

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['title']} — {report['format']}, {duration}s, {len(shots)} shots, "
              f"{caption_shots} captioned, {total_words} words of VO")
        for warning in warnings:
            print(f"WARN  {warning}")
        for error in errors:
            print(f"ERROR {error}")
        print("OK" if not errors else f"INVALID — {len(errors)} error(s)")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
