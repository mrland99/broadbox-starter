# Day 2 status (Talha's branch `talha/nozzle-camera`)

This file is kept up to date so the team can carry on without Talha. Newest entry first.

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
