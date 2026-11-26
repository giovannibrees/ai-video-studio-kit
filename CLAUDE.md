# AI Video Studio: guide for Claude Code

This repo makes short AI films (brand films, UGC ads, music videos) with a person approving every step.
Read `README.md` for the flow and `docs/SCRIPTS.md` before writing any script.

## The line (each step is a gate; never start a step before the previous one is approved)
1. Script: `projects/<name>/beats.json` (format in `docs/SCRIPTS.md`, templates in `templates/`).
   Run `python3 studio.py check <name>` and fix every FAIL before showing it.
2. Blocking: add a `sets` floor plan and a `blocking` block per row with people, then `python3 studio.py blocking <name>`.
3. The user approves the script and blocking on the review page (`python3 studio.py review <name>`).
4. `studio.py frames`: one sample first, then the batch after the sample is approved.
5. `studio.py takes`: several 480p draft takes per approved frame, each checked by `clip_qa.py`. A person picks one per shot.
6. `studio.py voices`, the user picks by ear, then `studio.py vo` and `studio.py music`.
7. `studio.py cut`: the draft film. Finals (`studio.py final`) only after the user approves the draft film.

## Rules
- Never spend credits on a step the user has not approved. `ledger.py` enforces sample-before-batch, three rounds per
  shot and a 10% reserve; never work around it.
- Show the cost before every paid step (`plan_check.py` for music videos, the estimate printed by each command).
- Keys live in `.env` only (written by `studio.py setup`). Never print, log or commit them.
- One subject, one action, one camera move per shot. No crowds, signs or writing in any prompt (`prompt_lint.py`).
- Describe every character's look explicitly (age, hair, skin tone, outfit) in `looks`, so the model does not drift.
- One cup per person, every prop listed once, people counted in every frame.
- Watch every take at full speed with `docs/REVIEW_CHECKLIST.md`; `clip_qa.py` catches about two thirds of defects.
- A "changes" note from the review page is added to the next prompt for that item; read it before regenerating.

## Realism rules (added 26 Nov 2026, method in `docs/REALISM.md`)
- All start frames go to the user as one board before any video credit. Never go shot by shot straight into video.
- One person per shot by default, voice-over instead of on-camera dialogue, one light source (a window, a lamp), ordinary
  faces with explicit age and skin detail. Prompts name equipment (lens, light in Kelvin, "handheld with low-frequency sway",
  "natural real-time pace"), never "cinematic", "realistic" or "8K".
- Location map per scene before any frame: each shot gets its own stretch of the set and its own camera direction. Two shots
  that face opposite ways never share a background.
- One fixed background plate per set; close and reverse shots are composites of the actor (`cutout.py`) on that plate.
- Run `frame_check.py` on every start frame and `peoplecheck.py`, `idcheck.py` and `clip_qa.py` on every take. Fix every
  FAIL before the user sees anything. An independent reviewer agent then checks every frame board and take batch with
  `docs/REVIEW_CHECKLIST.md`; never skip it for speed, and never show it your own conclusions.
- Never ask the video model to fold, open or close a product, to draw a caption, or to keep a product's shape while it
  moves through hands. Show start and end states; draw captions with `lens_caption.py`.
- Never put a product or brand name that is also a common word into a prompt. Describe the product instead.
- Props are clean unless the script says otherwise: cups clean with coffee in them, tables without crumbs or stains.
- Streets have a little life (one parked car, one far walker); interiors with extras give each extra a small action that
  changes across shots.
- Sound only of things the viewer can see. Use real recorded ambience, not generated beds, and check it is audible on
  phone speakers (300 Hz to 8 kHz).
- A recurring character keeps one fixed voice; place it on talking takes with `align_voice.py`.
- Drafts for every shot first. Final resolution, `finish.py` and the sound mix happen once, on the approved draft film.
- Budgets assume two rounds per shot.
