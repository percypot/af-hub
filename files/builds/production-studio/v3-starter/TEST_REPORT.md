# AF Production Studio V2 — development and re-acceptance audit

## Executive finding
The strongest correction is replacing whole-image optical-flow interpolation with a layered, limited-animation renderer. V2 is a better pre-production and motion-control prototype. It is not a professional-quality final animation system yet. No new art or test palette is owner-approved. All tests are 960×540, 24 fps, 2 seconds, silent, based on the three V1 audit mockups; actual source audio and Windows startup remain unverified. The layered art is a hand-coded, provisional reference-informed vector rig, not an AI-redrawn locked model. No live cloud or local generative model was available.

## What was implemented, and why
| V1 gap | V2 action | Acceptance outcome |
|---|---|---|
| Raster-only animation | Persistent scene graphs, conservative match by unique asset type or explicit matching ID, continuous transformations, articulated arms, stepped faces | 6 imported test boards, 18 checkpoint candidates across two rounds, six layered MP4s (3 in each round); compatible layer graph retained |
| Floating/duplicate prop | One prop object plus optional geometric hand contact, giver/receiver, chosen hand, transfer time, endpoint alignment, editable breakdowns | Round 2 one phone and calculated maximum nearest grip error 0 across 48 planned frames; visual stylisation still not production-level |
| Weak style fidelity | Redesigned main-character robe/body rig, source-object mask, references retained, raster AI/manual route preserved | More consistent than V1, but still schematic; true pose-matched reference art not established |
| Region replacement overwrites overlap | Source silhouette mask with later layers subtracted | 31,944 selected pixels in sample; every pixel outside mask identical |
| Inconsistent colour | Named shared material palette with invalidation | Recoloured Liam's robe on all six stills; all colour approvals reset, form approvals intact. Dark solid robe recolouring works in the layered path |
| Fragile interpolation | Independent graph checkpoint creation, edit and approve; optional contact, arc, camera and expression controls | Each round 2/3/4 interior checkpoints for A/B/C. No raster dissolve in layered path. Manual timings still require review |
| Clip lost on reopen | Embed generated media in project JSON, clear dependent approval/media on earlier changes | In-memory JSON serialize/reopen simulation restored approved video; colour edit removed dependent media and approval |
| No sequence | Pair manifest plus silent ordered assembly | 3 approved clips assembled into 6-second silent montage; skipped transitions not secretly invented |
| Audio | Local audio mux inherited and global invalidation when replacing/removing audio | Actual podcast waveform, automatic lip-sync and assembled audio remain untested/incomplete |
| AI setup | Existing reference-guided image adapter and configurable ComfyUI, added reachability check | ComfyUI unavailable (connection refused); server reports no OpenAI key, cloud call rejected without contacting provider. No live AI output |
| Interface | Retained four tabs, grouped top toolbars, added stage-specific inspector tools | Three full workflows per round through real Chromium UI; some advanced inspector panels now lengthy; no broad usability/accessibility test |

## Controlled comparisons
Two rounds, three cases, three methods on the same upgraded anchors within each round. Eighteen 2-second MP4 outputs (864 video frames at 24 fps), plus two six-second assembled previews. Optical flow and stepped comparisons were rendered with the actual local Python functions using the same approved anchor PNGs; layered rendered through the UI and Python frame encoder. Round 2 changes staging/framing and hand contact, so it is a revised scene, not a pixel-identical comparison against round 1.

A: B01 small translation. Flow produces acceptable rough motion at tiny displacement but can smear edge ink. Stepped poses are clean but less fluid. Layered is preferable for predictable transforms; the test is deliberately small, not evidence of walking/full-body action.

B: B03 angry-to-shocked, raised arms lowering. Optical flow creates mixed facial/arm lines, especially between distinct expressions. Step holds are intentionally discontinuous; useful for the sudden 'What?' beat. Layered interpolates arms while changing the face discretely. In round 2 the close-up was reframed to keep the facial features and shoulders visible. Real mouth shapes and phoneme timing, expressive acting, and exact locked facial proportions still need work.

C: B08 experimental phone handoff. V1 produced duplicate semitransparent phones. Round 1 layered motion eliminated duplication but lost visible grip briefly and stretched arms. Round 2 moved the actors closer, reduced prop size and aligned endpoint hands, then applied the same transfer-time constraint throughout. Raw graph-coordinate contact error was zero over 48 frames, and a single phone is present in all approved anchor graphs. This metric checks chosen grip points, not hand anatomy, finger closure, collision, or how convincingly the audience perceives weight. In the montage, Liam's off-hand remains a schematic reach pose, and the grip is stylised. These are not source-audio-approved performances.

## Verification scope
Browser test ran actual HTML/CSS/JS in Chromium in an isolated page; API calls relayed to the actual Python implementation through a test adapter. A separate real HTTP smoke test started the packaged server, received 200 for index and layered.js, encoded two frames through the HTTP API, rejected a foreign Origin (403), and confirmed missing credentials. Neither the Windows batch file nor browser local persistent storage on the user's computer was tested. Both test rounds reported zero page errors. Reopen check was JSON serialization/restoration in the browser, not a persistent IndexedDB restart. The evidence package contains reproducible scripts, comparison videos, screenshots, frame contact sheets, and project state. Tests used artificial approvals only. No audio track in these mockups. No API charges.

## Qualitative re-score (not benchmark or owner approval)
| Area | V1 | V2 working assessment | Target |
|---|---:|---:|---:|
| V4 integration | 8.5 | 9.0 | 9.5 |
| Interface | 8.0 | 8.0 | 9.0 |
| Enhance | 6.0 | 7.0 | 9.0 |
| Colour | 7.0 | 8.5 for rig; 7.0 raster | 9.0 |
| Intervals | 6.0 | 8.0 for matching graphs | 9.0 |
| Motion | 4.0 | 7.5 limited motion; 6.5 overall | 8.5–9.5 |
The production-quality targets are not fully met. Motion and enhancement remain the main gap, not the existence of an export button. Architecture now better supports repeatable movement, but arbitrary complex gestures and true professional art have not been shown.

## Next acceptance priorities
P0: create and approve actual reference-matched layered asset masters: head/expressions/visemes, sleeves, hands, costume regions, occlusion and silhouette masks. Test three actual storyboard poses against the locked sheets. Keep a fixed background plate and independently editable foreground layers. Test an actual image-edit model, then attach generated assets to rig without redrawing arbitrary crops. Do not count model setup as output quality.
P0: test a real multi-anchor or first-last-frame generative model on the exact same three shots. Check each approved anchor, time, identity, logo, palette, contact, temporal flicker; only accept it if better than the layered baseline. For FLF2V, render adjacent approved anchor pairs; check seam quality, duration and continuity. For LTX multi-guide, use explicit frame indices. Retain hard cuts and holds for jokes. No arbitrary interpolation across camera cuts.
P1: actual audio waveform and editable cue timeline, viseme tracks and source-offset mapping; non-destructive sequence assembly with all original audio; test video timing on approved podcast edit. Add proper two-joint IK, reach/collision limits, rotations, grip variants, head turns, blinks, editable holds and easing by object, plus precise timing of individual expression swaps. Support additions/removals and occlusion safely.
P1: improve asset segmentation, allow material assignments on generated art and carry independent layer art through all phases. Add typed mask import and reusable master versioning. Validate all 153 assets in transformed states, reference/logo readability for mirrored variants, long-project storage and Windows install.
P2: reduce advanced inspector scrolling with collapsed grouped controls; side-by-side reference/shot compare, zoom/pan, onion skin, keyboard shortcuts, beat search/filter, compact audio timeline. Add regression tests and user acceptance scoring before reporting 9/10.
