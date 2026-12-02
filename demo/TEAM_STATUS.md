# Day 2 status (Talha's branch `talha/nozzle-camera`)

This file is kept up to date so the team can carry on without Talha. Newest entry first.

## 2026-12-02, about 3:30 AM

**Done and pushed**
- The `nozzle_camera` version of the sandbox works in the simulation (`sandboxes/colony-picker/`): the camera is
  clamped beside the nozzle and looks straight down; any move can carry `"photo": true`; photos are perspective
  pictures (nearer things look bigger, tall things lean outward); the camera body can hit tall things just like
  the pin. The agent's text is `instructions-nozzle-camera.md`. The hidden true-answer protocol succeeds on all 30
  test decks, so every deck is solvable.
- Note: the hidden settings file `private/variants.json` on Talha's laptop is a STAND-IN estimated from the videos.
  Before packing, use Max's real file and add the `nozzle_camera` entry (camera offset, lens height, turn and field
  of view ranges) from the stand-in.

**Running now (each writes a progress file)**
- Two rival builders write the scripted reference strategy for the nozzle camera: A looks from high up first, B
  sweeps close up and touches. The one that succeeds on more decks with fewer experiments is shipped.
- A red team tries to break the sandbox: leaks of hidden values, cheap shortcuts, rendering and collision bugs.
- `mission-control/`: a live dashboard (7-step traffic light, camera photos, deck map), spoken and Slack
  notifications, a morning-after check of whether the tubes went cloudy, and GIF export for the slides.
- `hardware/`: a bridge from the same experiment format to the real Prusa (G-code over USB) and the Arducam,
  with safety limits and a dry-run mode. Nothing has been tested on the real printer yet.

**What the published example sandboxes do well** (from sandboxes.broadinstitute.org; full notes in
`demo/RESEARCH_EXAMPLES.md`): several hidden worlds scored as a mean, a budget that forces trade-offs, held-out or
staged answers, named shortcut strategies that score clearly worse, a reference strategy with a stated score, a
lab notebook with predictions, and a polished page (picture of the setup, a "how it works" list, a key-facts
table). Day 2 runs 8:30 AM to 1:30 PM.

## 2026-12-02, early morning

**Done**
- `demo/media/prototype_run1_10x.gif` and `prototype_run2_10x.gif`: the real Prusa colony picker running, sped
  up 10 times (from IMG_5205 and IMG_5206). Larger, sharper 6x versions (about 31 MB each) are on Talha's laptop
  in `~/broadbox/media/`.
- `demo/media/tube*_before_incubation_*.jpg`: the two culture tubes photographed twice each before the overnight
  incubation (tube 1 = IMG_5208 and IMG_5209, tube 2 = IMG_5210 and IMG_5211). The print behind the tube is
  readable, so the broth is clear. A cloudy tube after incubation means the pick worked.

**In progress**
- A third sandbox version, `nozzle_camera`: no fixed overhead camera. A small downward-looking camera (the
  Arducam autofocus USB camera) is clamped beside the nozzle, so the agent must move the nozzle to look around
  and build its own map of the deck before it can pick. Code in `sandboxes/colony-picker/`.
- A mission-control app that runs the agent, shows each camera photo and event live, and sends a spoken and a
  Slack notification when a run finishes or crashes. Code in `mission-control/`.

**How to run what exists** (from the repository root): `uv run broadbox check` inside
`sandboxes/colony-picker/` runs the sandbox's own tests. The hidden settings file `private/variants.json` is not
in git; use the team's real one (Max has it).
