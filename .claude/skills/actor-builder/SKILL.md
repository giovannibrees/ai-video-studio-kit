---
name: actor-builder
description: Build a fixed, human-looking recurring actor before any video work (PROCESS.md step 2, hard rule). Use for every new film or clip with a recurring person, when faces drift between shots, or when the client asks for real-looking actors.
---
# Actor builder

1. Approved face first: one real-skin face of the actor that the client picked.
2. `python3 actor_builder.py set <name> <face> "<look>"`: about 25 photos (angles, expressions, light, framing), same person, real skin.
3. `python3 actor_builder.py scout <name> <face> <video urls or files>`: about 10 more photos on real phone-shot bases (ref_scout),
   so the model learns real light, grain and skin. Search needs SCRAPECREATORS_API_KEY; otherwise paste URLs.
4. `python3 actor_builder.py sheet <name>`: contact sheet. An independent reviewer checks it at 100% (same person everywhere,
   no wax, no speckles, no age drift); drop bad photos.
5. The client reviews the sheet himself. Nothing is trained before his OK.
6. Train one Higgsfield Soul ID per actor (`soul_train_wizard`), save it as an Element, record ids in `assets/higgsfield-ids.md`.
7. Three test stills from the trained model go to the client. Only then frames and takes start, always with the trained id.
Never: one reference photo per take, AI upscaling of faces, rewording prompts to pass a content filter.
