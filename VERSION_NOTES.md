# AF Hub version notes

## Lip sync (AF_LipSync)
- v0002 (2026-12-18): built from Soundtrack Source v0002 (that export is not in the hub yet; only v0001 was found on Drive).
- v0003: no file found on Drive.
- v0004 (2026-12-19): v0002 with line 50 split to match Soundtrack Source v0001. Its mouth shapes come from a real Rhubarb Lip Sync 1.14.0 run on each line's clip (line 18's pieces kept from the by-ear split), as its readme says. Liam ln-0010 test: only 1 of 3 closed mouths lands (M in "underestimate" and P in "power" never close; "my" flutters three times).
- v0005 (2026-12-19): Liam ln-0010 only. Closed mouth forced on M in "underestimate" (frames 66-68), "my" held closed (frames 71-74), P in "power" closed (frames 83-85). Minimum 3-frame closed holds at 24 fps. Other lines unchanged. To watch: a 2-frame open gap between "underestimate" and "my".
- v0006 (2026-12-19): the v0005 closed-mouth rule on every line, Liam and Will. Every word with an M, B or P sound has a closed mouth for at least 3 frames at 24 fps (Rhubarb's own closed cue kept where it had one, otherwise forced in at an estimated spot inside the word). Closed-open-closed flutters with an opening under 2 frames merged into one hold unless a vowel shape sits in the opening. ln-0010 split by Percy's ear: ln-0010a Will "have the high ground", ln-0010b Liam "you underestimate my power" (v0005 cues kept), ln-0010c Will "don't try it". ln-0011 split: ln-0011a Liam's scream (end estimated at 66.95 s from the cues), ln-0011b Will "you were the chosen one...". 95 lines. Line times unchanged. Not rendered yet. Built by scripts/build_lipsync_v0006.py.
- v0007 (2026-12-19): v0006 plus line 11 split by Percy's ear: ln-0011a Liam's scream (62.7-66.7 s), ln-0011b Will "you were the chosen one" (to 68.97 s), ln-0011c Liam "what" (to 69.99 s), ln-0011d Will "you were the chosen one" (to 72.6 s), ln-0011e Liam "fuck really wait wait" (to 74.9 s). Percy marked 70.2 and 72.68 s; those two cuts sit at the edge of the nearest silence in the mouth cues. ln-0071 now ends at 362.0 s, matching the Source. Closed-mouth rule reapplied; every other line is the same as v0006. 98 lines. Built by scripts/build_lipsync_v0007.py.
- v0008 (2026-12-19): v0007 with ln-0012 ('yes', 74.9-75.5 s) changed from Liam to Will by Percy's ear; it moves to the Will track. Nothing else changed. To listen for on the first render: Will comes back in line 11 at 69.99 s, where Percy heard about 70.2 s.
- v0009 (2026-12-19): Will's 'yes' (old ln-0012) joined into his ln-0013, which now starts at 74.9 s. The id ln-0012 is retired. Mouth shapes unchanged. 97 lines.
- v0001: not found on Drive.

## Soundtrack Source export
- v0001 (2026-12-18): 81 lines with speaker, words and timings. No audio inside.
- v0002: exists outside the hub (with word timings); not added here.
- v0003 (2026-12-19): v0001 with every split the lip sync uses, so both list the same 95 line ids and speakers: ln-0010a-c, ln-0011a-b, ln-0018a-i, ln-0050aaa/aab/ab/b. Split lines carry splitFrom and a null hash (the hash needs the real audio). Unsplit lines exactly as v0001.
- v0004 (2026-12-19): replaces v0003. Built from the newer v0002 export (word times, real audio hashes for ln-0018a-i, ln-0071 trimmed so it no longer overlaps Will) with the same splits as lip sync v0006: ln-0010a-c, ln-0011a-b, ln-0050aaa/aab/ab/b. 95 lines, same ids and speakers as lip sync v0006. New split lines have hash null and splitFrom. The only time difference from lip sync v0006 is ln-0071's end (lip sync still has the untrimmed 362.1 s).
- v0005 (2026-12-19): v0004 with line 11 split the same way as lip sync v0007 (ln-0011a to e). 98 lines, same ids, speakers and times as lip sync v0007.
- v0006 (2026-12-19): v0005 with ln-0012 as Will. Its hash is null now, because the hash covers the speaker and needs the real audio to remake.
- v0007 (2026-12-19): v0006 with ln-0012 joined into ln-0013 (mergedFrom), ln-0012 retired. ln-0013's hash is null because its audio changed. 97 lines, matching lip sync v0009.

## Tools
- Storyboard Study v0.10 and v0.11, Sketchbook Studio v0.5, Screenplay Stage v0.1, Soundtrack Source (unnumbered Drive copy, dated 2026-12-18).
- 2026-12-19, 95-line versions: Soundtrack Source v3, Storyboard Study v0.12, Sketchbook Studio v0.6, Screenplay Stage v0.2. Each reads the same 95 lines as Source export v0004 and lip sync v0006 and is otherwise unchanged. Each keeps the older version's saved work: Soundtrack Source carries trims and cuts across; the Study and the Stage move anything saved on the old lines 10, 11, 50 (and 18 in the Stage) to one piece and mark it to be checked. Built by scripts/tools_95_lines/. Checked in a simulated browser (jsdom): no script errors, 95 lines listed.
- 2026-12-19, 98-line versions: Soundtrack Source v4, Storyboard Study v0.13, Sketchbook Studio v0.7, Screenplay Stage v0.3, reading Source export v0005 and lip sync v0007. Saved work carries over the same way, from the 95-line or the older versions. Checked in a simulated browser (jsdom): no script errors, 98 lines listed.
- 2026-12-19, line 12 as Will: Soundtrack Source v5, Storyboard Study v0.14 (shots made while line 12 was Liam's are marked 'line changed'), Sketchbook Studio v0.8, Screenplay Stage v0.4. Checked in a simulated browser: no script errors, 98 lines, line 12 shows Will.
- 2026-12-19, yes joined into line 13: Soundtrack Source v6, Storyboard Study v0.15, Sketchbook Studio v0.9, Screenplay Stage v0.5, all 97 lines. Soundtrack Source v6 adds a speaker switch for any line and Join with next line for any two neighbouring lines (keeps the ID and speaker of the longer one); both undo and redo, save in the browser and go into the export (a joined line lists mergedFrom). Checked in a simulated browser: no script errors; switch, join, undo, redo and reload all worked.

## Added 2026-12-19 (second release)
- Locked character art: Liam v05 (model sheet, full body, bust) and Will v01 (full body), taken from the Production Studio V3 starter. Liam v05 is now outdated: see "Locked character art" below.
- Image rounds: round 1 shots and round 2 cutaways (unzipped from their Drive zips), the round 3 kit (54 images) and two planning boards.
- Current builds: Director Review V10 (two Drive copies), AF Production Studio V3 starter (unzipped).
- Context: working script, round 2 Gemini prompts, Director Review V10 project saves.

## Locked character art
- Liam v06 (2026-12-19): the current locked Liam, with the AF cap. Files: P2a_liam_bust.jpeg and P1_liam_cap_5_angles.jpeg, the same files as in the round 3 kit. Percy confirmed this set on 2026-12-19.
- Liam v06 mouth sheets (2026-12-19): liam_v06_mouth_sheet_front.jpeg (copy of Gemini_Generated_Image_61f073ed63cbf524.jpeg, front on, even jaw) and liam_v06_mouth_sheet_angled.jpeg (copy of Gemini_Generated_Image_61f073ed63cbf524_1.jpeg, turned, uneven jaw). Percy locked both. Status: locked shapes, need neutral redraw (see the art rule below).
- Liam v05: OUTDATED. It wears the old HAT logo cap. Its files stay in files/art/locked-characters/liam/v05/ for the record, unchanged. Don't use them for new art.
- The Production Studio V3 starter's locked-art/liam_v05_bust.png is the same outdated HAT-cap Liam.
- Needs AF cap update (still drawn with the HAT cap), in the round 3 kit: Gemini_Generated_Image_5fa8347a432985e8.jpeg (expression sheet), Gemini_Generated_Image_36367cc4470db290.jpeg (poses: running, sitting, lying down) and Gemini_Generated_Image_36367cc4470db290_1.jpeg (full body). No art has been changed.
- Checked with the same message and fine as they are: Gemini_Generated_Image_92f2d75c59ce0b6f.jpeg (studio with both hosts) already shows the AF cap. AF Studio BG.jpeg (empty studio), the two mouth sheets (Gemini_Generated_Image_61f073ed63cbf524.jpeg and _1) and the eye sheet (Gemini_Generated_Image_1237b37d431f7b3f (3).jpeg) show no cap.

## Art rule: expressions (Percy, 2026-12-19)
- Neutral is the default talking face. Liam and Will don't talk while smiling by default.
- Smiling should be rarer than angry. Use a smiling mouth only on lines marked happy.
- The locked mouth sheets lean happy: the rest mouth (X) curves up, B and G read as grins, and the open shapes (C, D, E, H) have upturned corners. Still needed: a neutral mouth set with level corners as the default, plus an angry or serious set. No art has been changed yet.

## Left out of the hub on purpose
- All raw and full podcast audio (the 07 Audio source files folder), and every zip (contents unzipped where included).
- The essays folder, older builds (Director Review V4, V8, V9, Production Studio V2, old build zips), JSON backups.
- The handover note and the workflow doc, until Percy says they can be public.

## Rule
New versions go in a new folder next to the old one. Files under files/ are never changed or deleted after they are added.
