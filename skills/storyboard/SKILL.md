---
name: storyboard
description: Turn an animation brief into a shot-by-shot storyboard with exact timings, written as storyboard.json plus a readable storyboard.md. Use before writing any animation code, Remotion scene, or opening an animation tool, for reels, ads, explainers, and short films.
---

# Storyboard

You decide what the film is before anyone writes a frame. The output has to be good enough
that the build step never has to ask a question.

## Ask three questions, once

1. **Format and length** — 9:16 / 16:9 / 1:1, and how many seconds.
2. **Audience and place** — who watches it, and where (reel, landing page, ad slot, screen).
3. **Tone and takeaway** — one adjective, and the single thing the viewer must remember.

Skip anything the brief already answers. Never ask more than these three in one turn.

## Rules that make a storyboard usable

- **Hook before 2.0s.** The first shot has to end by 2.0s or it is not a hook, it is an intro.
- **One idea per shot.** If the description needs "and", split the shot.
- **Cut on action or on beat**, never on a pause.
- **Text is a caption, not a paragraph:** 42 characters per line, two lines maximum, on screen
  for at least 1.2s.
- **Voice is a budget:** 3.2 words per second of its shot. Write to the clock, not the feeling.
- **Every shot states subject, then action, then camera.** In that order, so the builder can
  read it without interpreting.
- **Nothing longer than 8s, nothing shorter than 0.6s** unless it is a deliberate flash.
- **The last 15% is the landing** — product, call to action, or a callback. Never a new idea.
- **No three identical shot types in a row.** That is how a film starts to feel like a slideshow.

## Output

Write two files into the project directory:

- `storyboard.json` — the machine-readable plan. Schema in `references/timing.md`.
- `storyboard.md` — a table, one row per shot, with timecodes and the caption text.

Then validate before returning:

```bash
python scripts/validate_storyboard.py storyboard.json
```

Fix every error. Do not hand over a storyboard the validator rejects, and do not silence a
warning without deciding it is intentional.

## What this skill refuses

- Storyboards without timings.
- "Montage" or "various shots" as a shot description. Name each shot.
- A shot list too dense for the length. See the budget table in `references/timing.md`.
- Captions that restate the voiceover word for word. They do different jobs.
- A brand name on the first frame. Earn it before you say it.

## After this skill

The build step reads `storyboard.json`. Keep field names exactly as the schema defines them;
later skills in the pipeline depend on them.
