# V3 starter (17 Dec 2026)

Small, tested changes on top of Production Studio V2. Everything else is unchanged V2.

1. `v10-assets.js` replaces `v4-assets.js` in index.html. It is the asset library extracted unchanged from Director Review V10, so V10 sets and props (Almost Friday studio, Mustafar variants, Will as Anakin, etc.) render.
2. V10 custom (uploaded) assets: `customAssets / customEntry / customByKey` added at the top of `v10-assets.js`; the importer stores `customAssets` on the project.
3. Importer accepts the V10 project JSON (button renamed "Import storyboard (V10 / V4)").
4. `studio_server.py` serves `/v10-assets.js` (it only serves a fixed list of files).
5. Liam robes v05 is LOCKED (approved 11 Dec 2026). The draft header on its sheet was a labelling mistake: `locked-art/AF_illus_liam-robes-model_LOCKED_v05.png` is the same art with a LOCKED header, and it replaces the old copy in `references.js`. The original sheet is not overwritten elsewhere.
6. `locked-art/`: transparent cutouts of the locked full-body Will (robes LOCKED v01) and Liam (robes LOCKED v05) plus a Liam bust, cut from the reference sheets with no redrawing. Not yet wired into the rig.

Tested: headless Chrome via the local server imported `Almost_Friday_V10_project_round2.json` (4 selected B01 boards, 0 unknown assets) and rendered the V10 studio set.

## 18 Dec 2026: reads "Export for studio" from Director Review V10.8

7. The importer also takes the new studio export (`format: almost-friday-storyboard`, version 1). Each imported shot carries its lines, start and end time (seconds set from the audio), per-word timings for mouths (cut-off words marked), speakers and speaker locks, flags, paid-upgrade and hero tags, the video prompt and its camera cuts. The whole audio timeline and camera track per beat are kept on the project as `timeline`.
8. A file it can't read is rejected with a clear message naming the file and what's wrong (not JSON, wrong format, newer version, missing beats/lines/shots). The open project is left untouched.

Tested in headless Chrome through the local server: 141 boards imported, 0 unknown assets, 1,047 timed words, speaker lock and hero tag kept; four bad files each gave their own error.
