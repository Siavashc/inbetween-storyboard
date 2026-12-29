# storyboard

[![listed on skills.pub](https://skills.pub/api/claim/badge?repo=Siavashc%2Finbetween-storyboard)](https://skills.pub/en/repo/Siavashc/inbetween-storyboard)

A Claude Code skill that turns an animation brief into a shot list with real timings, captions
that fit a phone, and a voice budget that matches the clock. Output is two files: a machine
readable `storyboard.json` and a `storyboard.md` table a human can read.

Most "storyboard" prompts return vibes: *wide shot, then montage, then close up*. This one
returns something a build step can consume, and refuses the boards that would fail in public.

> **Install in one line:** `cp -r skills/storyboard ~/.claude/skills/` — or as a plugin: `claude plugin marketplace add Siavashc/inbetween-storyboard`.

## Install

**As a plugin (Claude Code):**

```bash
claude plugin marketplace add Siavashc/inbetween-storyboard
claude plugin install storyboard@motionkit
```

**As plain files:**

```bash
cp -r skills/storyboard ~/.claude/skills/storyboard        # macOS / Linux
```

```powershell
Copy-Item -Recurse skills\storyboard "$env:USERPROFILE\.claude\skills\storyboard"   # Windows
```

Restart Claude Code. Then ask for a storyboard for a 20 second vertical reel, or invoke the
skill directly. It asks three questions, once: format and length, audience and place, tone and
the one thing the viewer must remember.

## What it enforces

- The hook ends by 2.0s
- One idea per shot; "and" means split the shot
- Captions are 42 characters per line, two lines maximum, on screen at least 1.2s
- Voice is 3.2 words per second — write to the clock
- Nothing longer than 8s or shorter than 0.6s
- No three identical shot types in a row
- The last 15% is the landing, never a new idea

## Validate a board

```bash
cd skills/storyboard
python scripts/validate_storyboard.py examples/demo-storyboard.json
# MotionKit — 20 second promo — 9:16, 20.0s, 8 shots, 5 captioned, 25 words of VO
# OK
```

The validator is the point. It checks contiguity, frame budget, caption limits, voice budget,
enums and shot rhythm, and exits non-zero with one line per problem. A board that fails it is
not a storyboard, it is a wish.

```bash
python tests/run_tests.py
# 8/8 passed
```

## What is inside

```
SKILL.md                     the workflow and the rules
references/timing.md         shot budgets by length, safe zones, JSON schema
references/shot-grammar.md   nine shot types, camera moves, sequence shapes
scripts/validate_storyboard.py
tests/run_tests.py
examples/                    a brief, its 20s board, and the readable table
```

## The rest of the pipeline

The paid pack adds scene build, a Remotion scaffold with frame-count checks, captions with a reading-speed limit, beat sync, motion review, export, asset prep, title cards and project config.

If you only want to test one idea from it: the free [caption length and reading-time checker](https://getmotionkit.web.app/tools/caption-length) runs the same limits in your browser, no signup.

## Licence

Free to use, modify and ship inside your own work, commercial included. Do not resell or
redistribute the skill files themselves. See `LICENSE`.

This is one skill from the MotionKit pack: storyboard, scene build, Remotion code, captions,
beat sync, motion review, export, assets, titles and project config.

