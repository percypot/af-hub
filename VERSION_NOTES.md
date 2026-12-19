# AF Hub version notes

## Lip sync (AF_LipSync)
- v0002 (2026-12-18): built from Soundtrack Source v0002 (that export is not in the hub yet; only v0001 was found on Drive).
- v0003: no file found on Drive.
- v0004 (2026-12-19): v0002 with line 50 split to match Soundtrack Source v0001. Liam ln-0010 test: only 1 of 3 closed mouths lands (M in "underestimate" and P in "power" never close; "my" flutters three times).
- v0005 (2026-12-19): Liam ln-0010 only. Closed mouth forced on M in "underestimate" (frames 66-68), "my" held closed (frames 71-74), P in "power" closed (frames 83-85). Minimum 3-frame closed holds at 24 fps. Other lines unchanged. To watch: a 2-frame open gap between "underestimate" and "my".
- v0006 (2026-12-19): the v0005 closed-mouth rule on every line, Liam and Will. Every word with an M, B or P sound has a closed mouth for at least 3 frames at 24 fps (Rhubarb's own closed cue kept where it had one, otherwise forced in at an estimated spot inside the word). Closed-open-closed flutters with an opening under 2 frames merged into one hold unless a vowel shape sits in the opening. ln-0010 split by Percy's ear: ln-0010a Will "have the high ground", ln-0010b Liam "you underestimate my power" (v0005 cues kept), ln-0010c Will "don't try it". ln-0011 split: ln-0011a Liam's scream (end estimated at 66.95 s from the cues), ln-0011b Will "you were the chosen one...". 95 lines. Line times unchanged. Not rendered yet. Built by scripts/build_lipsync_v0006.py.
- v0001: not found on Drive.

## Soundtrack Source export
- v0001 (2026-12-18): 81 lines with speaker, words and timings. No audio inside.
- v0002: exists outside the hub (with word timings); not added here.
- v0003 (2026-12-19): v0001 with every split the lip sync uses, so both list the same 95 line ids and speakers: ln-0010a-c, ln-0011a-b, ln-0018a-i, ln-0050aaa/aab/ab/b. Split lines carry splitFrom and a null hash (the hash needs the real audio). Unsplit lines exactly as v0001.

## Tools
- Storyboard Study v0.10 and v0.11, Sketchbook Studio v0.5, Screenplay Stage v0.1, Soundtrack Source (unnumbered Drive copy, dated 2026-12-18).

## Added 2026-12-19 (second release)
- Locked character art: Liam v05 (model sheet, full body, bust) and Will v01 (full body), taken from the Production Studio V3 starter.
- Image rounds: round 1 shots and round 2 cutaways (unzipped from their Drive zips), the round 3 kit (54 images) and two planning boards.
- Current builds: Director Review V10 (two Drive copies), AF Production Studio V3 starter (unzipped).
- Context: working script, round 2 Gemini prompts, Director Review V10 project saves.

## Left out of the hub on purpose
- All raw and full podcast audio (the 07 Audio source files folder), and every zip (contents unzipped where included).
- The essays folder, older builds (Director Review V4, V8, V9, Production Studio V2, old build zips), JSON backups.
- The handover note and the workflow doc, until Percy says they can be public.

## Rule
New versions go in a new folder next to the old one. Files under files/ are never changed or deleted after they are added.
