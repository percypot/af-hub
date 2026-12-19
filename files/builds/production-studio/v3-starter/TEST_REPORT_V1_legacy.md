# V1 verification report

## Executed tests
- Chromium: created two populated boards using the actual supplied Interactive Review V4 data model and imported the resulting JSON backup through the Production Studio file chooser. Each board included four objects and an ink path. The import resolved all object references.
- Selected rectangle compositing: imported a small red test patch; inspected pixel values inside and outside the selection. Undo/redo restored the prior candidate state.
- Colour: approved each endpoint, used the bounded bucket fill through a browser click, checked stored fill metadata, and approved the two coloured stills.
- Interval stage: generated two internal optical-flow stills at 1/3 and 2/3 of the 1.5-second interval using the real local server. Approved the frames individually and locked the interval.
- Motion: used the real local FFmpeg encoder, rendering the four anchors to a 960×540 H.264 MP4. Verified the video is 24 fps, 36 frames and 1.5 seconds long; an AAC track of 1.5 seconds was present, using a synthetic test tone. No original podcast audio was available for the test.
- Changed the previously approved colour and confirmed interval/motion approval invalidation. Reopened the test project backup and verified the saved approval metadata was restored.
- Tested colour seed transfer on a translated circle (30 pixel move), manual job ZIP packaging, and a separate local cut render.
- ComfyUI adapter: tested upload, placeholder substitution, job submission, output polling and image retrieval with mocked responses. No installed model was run.
- OpenAI Images adapter: tested request construction, region mask alpha and output cropping with a mocked response. Verified unconfirmed cloud submission was rejected. No actual API request or charge.
- JavaScript syntax check: passed. Chromium reported no uncaught page errors in the end-to-end test.

## Test environment / limits
The browser sandbox did not permit direct file/localhost navigation; the UI was loaded as an isolated browser document, with API calls relayed through a test adapter to the actual loopback Python server. Windows launcher, installation on the user's PC, real GPU workflows, actual cloud model responses, browser persistence across a normal localhost session, original-audio alignment, and production-grade complex motion were not verified. The demo is an engineering test with provisional art, not an approved animation or a measure of final style fidelity. Local optical flow may distort large pose changes. The first real sequence should be a short expression or gesture test before committing a full pilot.
