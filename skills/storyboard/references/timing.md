# Timing, budgets, and the schema

## How much story fits in a length

| Length | Shots | Words of VO | Caption shots | Notes |
|---|---|---|---|---|
| 6s bumper | 2–3 | 0–8 | 1 | One idea only |
| 15s reel | 5–7 | 25–40 | 3–4 | Hook ≤ 2s, landing by 13s |
| 20s promo | 7–9 | 40–55 | 4–5 | The workhorse length |
| 30s ad | 9–12 | 60–85 | 6–7 | Two beats, one turn |
| 60s explainer | 14–20 | 130–170 | 8–10 | Chapter it: setup, turn, proof, ask |
| 120s short | 25–35 | 280–350 | 12–16 | Needs a real second act |

If the shot count exceeds the row, the idea is too big for the length. Cut an idea, not a second.

## Default shot durations

- Hook: 0.8–1.6s
- Establishing: 2.0–3.0s
- Action beat: 1.2–2.5s
- Proof / detail: 2.0–3.5s
- Landing: 2.0–3.0s

Cuts land faster as energy rises. If every shot is the same length, the film has one speed,
which is the same as no rhythm.

## The 3.2 words per second rule

Speech at a comfortable pace is 3.0–3.4 words per second. Write the line, count the words,
divide by 3.2, and that is the minimum seconds the shot needs. If the shot is shorter, cut words.
Never speed up the voice to fit.

## Safe zones

- **9:16:** keep text inside the middle 80% vertically. Bottom 220px of a 1920px frame belongs
  to platform UI, top 180px to the header.
- **16:9:** keep text 8% in from every edge; broadcast safe is 5%.
- **1:1:** centre square crop is safe; corners are not.

## Schema — storyboard.json

```json
{
  "project": {
    "title": "string",
    "format": "9:16 | 16:9 | 1:1",
    "fps": 30,
    "duration_s": 20.0,
    "audience": "string",
    "tone": "string",
    "takeaway": "string"
  },
  "shots": [
    {
      "id": 1,
      "start_s": 0.0,
      "end_s": 1.5,
      "shot_type": "wide | medium | close | macro | over_shoulder | top_down | pov | insert | graphic",
      "subject": "what is on screen",
      "action": "what changes during the shot",
      "camera": "static | push_in | pull_out | pan_left | pan_right | tilt_up | tilt_down | orbit | handheld | whip",
      "transition": "cut | match_cut | whip_pan | dissolve | flash | none",
      "on_screen_text": "caption text or empty string",
      "vo": "voiceover line or empty string",
      "notes": "optional build note"
    }
  ]
}
```

Rules the validator enforces:

1. Shots are contiguous, start at 0.0, and the last one ends at `duration_s`.
2. Every shot is between 0.6s and 8.0s.
3. Shot 1 ends at or before 2.0s.
4. Caption lines are at most 42 characters, at most two lines, shown for at least 1.2s.
5. VO fits at 3.2 words per second.
6. Ids are unique and sequential.
7. No three identical `shot_type` values in a row (warning, not error).
