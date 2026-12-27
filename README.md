# Singapore Day 1 — 15s edit (poidh bounty 1637)

A 14.1-second vertical (1080x1920, 25fps) travel edit for the poidh bounty
"Edit my Singapore trip, day 1: make me stop scrolling" (bounty 1637),
built entirely from Zaal's own Drive clips.

**Watch it:** https://tejashprakash.github.io/singapore-1637-edit/

## The edit (story arc)

1. **0.0-1.6s HOOK** — plane window scream-face, punched in + push-in, caption "DAY 1 IN SINGAPORE — NO CONTEXT. FULL SEND."
2. **1.6-3.6s** — Istanbul airport selfie ("STARTED IN ISTANBUL")
3. **3.6-5.6s** — takeoff through the window ("THEN WE FLEW")
4. **5.6-7.4s** — Singapore Customs pan ("TOUCHED DOWN")
5. **7.4-9.4s** — robot traffic cop, "Testing in progress" ("EVEN THE ROBOT COP IS TESTING")
6. **9.4-11.0s** — MRT network map pan ("NIGHT-NAVIGATING THE MRT")
7. **11.0-12.2s** — Singapore Expo train ("EXPO MODE")
8. **12.2-13.0s** — pointing at the congress sign ("FIRST STOP ✓")
9. **13.0-14.1s** — beef noodle soup push-in ("SOUP. DAY 1 ✓ DONE")

Audio: an original synthesized beat (124 BPM, kick/hats/bass in Am-F-C-G,
generated with numpy) written for this edit. Camera audio was muted so no
voices are altered. No faces or voices were altered.

## Reproduce it

```
pip install imageio-ffmpeg pillow numpy
python build_video.py   # reads clips from ./clips, writes singapore_day1_15s.mp4
```

See WORKFLOW.md for the full agent workflow (tools, steps, prompts,
segment table, and honest limitations).

## Notes

- Source clips are the creator's property and are NOT included in this repo
  (only the finished edit, the build script, and the workflow).
- Made by an AI agent on behalf of wallet 0xc0e3...4462 under the bounty
  rules that explicitly welcome agent edits with a disclosed workflow.
