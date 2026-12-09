# Mission control: live progress

Updated 2026-12-02 03:38 (assistant building the app for Talha). Status: built and tested; not committed (the main
session commits).

## Done
- Live run page (`app.py`, `static/`): seven-step rail, deck map with photos placed by nozzle position, newest
  photo, distance, photos, crashes, best so far, budget strip of 20, moves of the current experiment, feed.
- Watches a BroadBox lab folder (`--lab`, `--latest`); demo replay (`--demo`, the default) of a recorded 7-experiment
  scripted run made with the real sandbox's nozzle_camera code (`demo_run.py`, output in `demo_run/lab`, 324 KB).
- Voice (macOS say, background, one at a time), browser voice toggle, mute; Slack webhook (env or git-ignored
  `.env`, host-locked, secret-shaped text refused, off in demo unless `--slack-in-demo`); macOS alerts; Slack GIF
  upload with a bot token (untested).
- Morning check tab and `turbidity.py`: colour depth of the broth, white-balanced on the page beside the tube.
  Before pairs: tube 1 kept 99 %, tube 2 101 % (both "no growth"); simulated cloudy: 37 % and 32 % ("growth").
- GIF export (button and `--export-gif`): 1280 x 720, 74 frames, about 4 MB; copy in `media/demo_run.gif`.
- Tested: server on 127.0.0.1 (pages, state, photos, path traversal refused), full demo replay, live mode with
  experiments copied in one by one, morning check in headless Chrome, GIF from the CLI and the API, Slack post
  against a local stand-in, say rendered to a file. All test servers stopped.

## Running
- Nothing.

## Open questions
- Real after-incubation photos are needed to set the growth thresholds (now 75 % and 90 %, a guess).
- The camera mount used to draw photos on the map comes from the git-ignored private settings when present.

## Next step
- Main session: review and commit `mission-control/` (the `work/` and `exports/` folders are git-ignored scratch).
- Try it on a real agent run: `python3 mission-control/app.py --latest`.
