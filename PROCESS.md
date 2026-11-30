# PROCESS: from script to final clips (binding, 30 Nov 2026)

The client's rule: this is the only way a video is made. Every step has a gate. No credit is spent on a step until the gate
before it has passed, and `scene_gate.py` checks it. Each step names the
failure it prevents; every one of those failures already happened once.

## Step 1. Intake and script
- Fill `INTAKE.md` (product, audience, call to action, length, format, voices, budget). Ask once for anything missing.
- Write the script and a beat table per scene: per shot the picture, the action, the framing, the line over it, and what the
  viewer must understand. Run `script_check.py`.
- Gate 1: the client approves script, beat tables and the budget envelope.
- Prevents: shots that make no sense, missing narrator lines, zooms nobody asked for.

## Step 2. Cast the actors and train a fixed face model per actor (hard rule)
- For every recurring actor: one approved face (real skin, the client's pick), then about 25 photos of that same person
  (`actor_set.py`): varied angles, expressions, light and framing, real unretouched skin, same age.
- Add about 10 photos per actor on real-photo bases with `ref_scout.py` (real phone clips as base for light, grain and lens; the face is always the actor's, face check against the source person), so the trained model learns real skin.
- The client reviews the photo sets before any training.
- Reviewer checks the set at 100%: same person in every photo, no speckles, no wax, no age drift. Drop bad photos.
- Train one Higgsfield Soul ID per actor and save it as an Element. Record the ids in `assets/higgsfield-ids.md`.
- Every frame and every take of that actor uses his Soul ID or Element. A single reference photo is never enough.
- Gate 2: the client approves a contact sheet of each actor (the set plus 3 test stills from the trained model).
- Prevents: faces that drift between shots, changed noses, waxy or painted skin.

## Step 3. Locations, vehicles and sound plan
- One real reference photo per location (the client's photos first) and per vehicle. Vehicles are always generated from a real photo,
  never pasted in. Plates blank, no signs or text.
- Location map per scene: where each shot stands, which way it faces, what moves in the background and in which direction.
- Sound plan per scene: street bed, vehicle sounds tied to the picture, background talk as fragments, narrator, dialogue.
- Prevents: fake coaches, wrong-side backgrounds, silent streets, talk without sound.

## Step 4. Start frames
- Framing: waist-up or closer whenever a face matters. Full-body wides only to establish a place.
- Generate each scene's first frame from the Soul ID stills, the location photo and the vehicle photo. Later shots of a scene
  start from the restored out-frame of the shot before (`restore_out.py`), at most 2 to 3 chained shots, then a
  fresh frame from the Soul ID.
- Face pass on every face (soften then restore, face-sized crop, pose and expression locked), speckle cleanup, plates blank.
- Reviewer on every frame against its beat row. `scene_gate.py render <shot>` must say OK.
- Gate 3: the client sees the frame board of the scene.
- Prevents: ghosted faces, changed expressions, pasted objects, detail loss over chains.

## Step 5. Takes (clip by clip, batches of 3)
- Anyone who talks gets a voice-driven take (audio reference): the visible talker, the background talk, the line.
- Two 480p drafts per shot, reviewer picks against the beat row (action happens, nobody frozen, reaction readable,
  eyelines, mouths, identity, background, text). Only the pick goes to 1080p from its draft.
- Never AI-upscale a 480p draft with faces. If a 1080p final is blocked, retry it identically or re-take; never reword a
  prompt to get past a content filter.
- Prevents: frozen talkers, wrong reactions, invented faces.

## Step 6. Assemble the scene
- `assemble.py`: frame-exact, no frame-rate filter, every join matched in position, color and sharpness,
  every frame used once.
- a scene mix script for sound: street bed, vehicle, talk fragments, narrator, the line 6 dB over the bed,
  only the speaker's voice kept from talking takes. Sound changes never touch the picture (framemd5 check).
- Reviewer on the whole scene with the beat table: story sense, joins, sharpness within 25%, faces, background, sound.
- `scene_gate.py send` must say OK.
- Prevents: hops, flashes, color jumps, soft last shots, buried lines, stray voices.

## Step 7. Deliver the scene
- Desk first (file plus row with review flag, status, totals), then the message with what changed and the project totals.
- Repos committed and pushed after every step.
- Gate 4: the client approves the scene. Only then the next scene starts.

## Step 8. Film
- When all scenes are approved: full draft film with music and the final mix, reviewer, the client's yes, then finals and
  delivery (1080p master, 4K if asked), desk, Drive.
