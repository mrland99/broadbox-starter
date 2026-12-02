# Day 2 status (Talha's branch `talha/nozzle-camera`)

This file is kept up to date so the team can carry on without Talha. Newest entry first.

## 2026-12-02, about 10:45 AM: overnight runs analysed, report and slide ready

- `demo/DAY2_REPORT.md`: the Day 2 report for 11:30 (is it good enough, what goes wrong, one change tested on fixed decks).
- `demo/media/overnight_runs_steps_map.png` and `agent_runs_distance_experiments.png`: plots of all overnight runs;
  each run's notebook and experiment log in `demo/overnight_runs/`.
- `demo/pitch_slide/`: the filled pitch slide (overnight results plus the nozzle-camera work); also in Talha's Downloads.
- Six of six Claude Sonnet 5.5 trials on the nozzle-camera version handed in a working, robust protocol.

## 2026-12-02, about 9 AM: a real AI agent handed in a successful protocol

- Claude Sonnet 5.5, on the current sandbox (photo costs and the robustness rule), handed in a protocol BroadBox
  scored as a success: all seven steps, no crash, pure tubes, robust success 1 (works on all 16 hidden copies);
  1,270 mm, 21 moves, 7 experiments, 8.5 of 10 credits. Evidence: `demo/trials/sonnet55_scored/`. Rerun any time
  with `demo/trials/run_trial.sh sonnet` (uses the Claude login when no API key is set).
- VerifyBench with a vision judge (Claude Sonnet through the Claude login): 79% right on 48 frames and no faulty step
  passed as done (0 of 30); the colour-rule judge is 85% right and passed 2.
- The Mac is kept awake until 5 PM.

## 2026-12-02, mid-morning: robustness, photo costs, Step Verifier (all pushed, check passes)

- Photo costs (nozzle_camera): 10 credits, 1 per experiment plus 0.25 per photo. The shipped strategy spends 5.
- Robustness: every protocol is replayed on 16 hidden copies of the deck with stated rig errors (printer 0.1 mm,
  pin 0.2 mm, agar tilt 0.5 mm, tubes 0.3 mm) and must work on 12. Shipped strategy: works on all copies, 20 of 20
  decks. A razor-thin protocol planned with perfect knowledge fails on 19 of 20 decks.
- Step Verifier + VerifyBench (`mission-control/verify.py`, `verifybench.html`): judges each step from the robot's
  own camera frame against physical ground truth. Rule judge 85% on 80 frames. The vision-model judge is written but
  not run (no API usage left).
- One-command real-agent trial with the hand-in fix: `demo/trials/run_trial.sh` (needs an API key with usage).

## 2026-12-02, about 7 AM: real AI-agent result, and an API limit

**Done and pushed**
- A real AI agent (Claude Sonnet 5) played the nozzle-camera sandbox on a hidden deck. It calibrated the camera
  itself, recovered from a crash, and in experiment 11 replayed a full protocol with no crash (all seven steps,
  tubes pure, 17 moves, about 1,184 mm). It could not formally hand it in because our trial setup gave it no tool
  to write the answer file. Evidence: `demo/trials/sonnet5_nozzle_camera/` (notebook, reasoning record, experiments
  1 and 11, a GIF of every photo it took). Codex stopped after 5 experiments (OpenAI spend cap).
- The showcase page scoreboard now has measured numbers (20 simulated decks): reference answer 1,125 mm,
  scripted strategy 1,111 mm and 20 of 20 decks, AI agent 1,184 mm (one trial), both shortcuts fail on 20 of 20.
  A new page section, "A real AI agent, driving the nozzle camera", tells the run's story honestly.

**Blocked: API usage limits**
- The Anthropic API key in this laptop's environment hit its workspace usage limit ("regain access on
  2027-01-01"). That stopped: the background build agents for P3/P4 (robustness score, photo costs) and P5 (Step
  Verifier), and any further `claude -p` trial agents. The unfinished P3/P4 edit is saved, not applied, as
  `sandboxes/colony-picker/local/P3P4_unfinished_sandbox.patch` (local only); `sandbox.py` is back at the committed
  version, which passes `check`.
- To unblock: raise the workspace limit in the Anthropic console (or use another key), and raise the OpenAI spend
  cap for Codex. Then P3/P4/P5 from `demo/NEXT_LEVEL_PLAN.md` can resume.
- Trial-harness lesson for next time: give the agent a way to write `submission/moves.jsonl` (Claude Code in
  `--bare` mode needs `Edit(submission/**)`, not `Write(...)`, in its allowed tools).

## 2026-12-02, about 6 AM: sandbox passes check; real AI agents are playing it

**Talha, when you wake up (8:30)**
1. Morning-after tubes: photograph both tubes against the same printed page, lamp and angle as the before photos
   (`demo/media/tube*_before_incubation_*.jpg`), plus an uninoculated broth tube from the same batch that sat
   overnight as the negative control. Mission Control's "Morning check" tab (or
   `python3 mission-control/turbidity.py BEFORE.jpg AFTER.jpg`) gives growth yes/no. If a tube is cloudy, streak it
   for purity (read tomorrow).
2. Bench check 3 (first motion test), then `hardware/examples/look_around.json` for six real nozzle-camera photos and
   one grid photo from a known height to measure the Arducam's field of view.
3. Read `demo/NEXT_LEVEL_PLAN.md` (the plan to beat ProtoCopilot and the example sandboxes). Its bold decisions were
   taken under your "auto-approve" message; veto anything you disagree with.

**Done and pushed**
- `broadbox check` passes for all three versions: "nothing found blocks submission". The nozzle-camera lines are in
  SPECIFICATION.md (written under Talha's blanket approval; review the wording). The reference answer is now planned
  with the true deck by the shipped strategy's route planner, so it is the best route `check` sees.
- Builder A's strategy is shipped (60 of 60 decks, 2 experiments). Builder B also solved 60 of 60, but its one-shot
  mode relies on liquid depths learned on other decks, so A stays.

**Running now**
- Real AI agents playing a frozen copy of the sandbox (commit 810e5fb, folder `~/broadbox/trial-freeze`, runs in
  `~/broadbox-trials/`): Claude Sonnet 5 and OpenAI Codex, each on its own nozzle-camera deck. (Claude Opus 5.5 was
  stopped by its safety filter on the opening message, a false positive on the biology wording.)
- P3 + P4: a robustness score (each protocol replayed on 16 hidden perturbed copies of the deck; finished only if it
  completes on at least 12) and photo costs (10 credits: 1 per experiment, 0.25 per photo).
- P5: the Step Verifier in Mission Control (vision-model verdict per step from the robot's own camera frames, voice
  and Slack on red), benchmarked against planted faults with physical ground truth.

## 2026-12-02, morning: where everything stands

**Done and pushed**
- `nozzle_camera` sandbox version, fixed after a red-team review (honest colour key for tube and box openings,
  objects cut at the lens instead of vanishing, full-footprint camera collisions, its own deck salt, the touch
  rule and the camera's size in the agent's text, the pin drawn in depth order so it disappears into a tube).
- Reference strategy for `nozzle_camera`: `strategies/probe_then_protocol.py` calls `strategies/_nozzle_camera_scan.py`
  (the winning builder). Local bench: 60 of 60 decks, 2 experiments each, about 1,220 mm of travel. The shortcut
  strategy (guess a typical layout) succeeds on 0 of 8 in a spot check. The red team's careful strategy also
  succeeds on every deck; every shortcut it tried (no calibration, camera assumed on the nozzle, flat grid) scores 0.
- Showcase page `demo/site/index.html` (open it in Chrome): drive the nozzle camera yourself; "Show only what the
  agent knows"; the real runs side by side, synchronised step by step.
- `mission-control/` (live dashboard, voice and Slack, morning-after tube check) and `hardware/` (real Prusa +
  Arducam bridge with safety limits and dry run).

**Still to do**
1. Add the `nozzle_camera` lines to `SPECIFICATION.md` (five items) and an example report in
   `examples/nozzle_camera/report.json`. The specification is the scientist's words, so Talha confirms the draft.
   Until then `broadbox check` reports hard failures for this version.
2. Swap in the team's real `private/variants.json` (Max) and keep the `nozzle_camera` entry from the stand-in.
3. The hidden "true answer" protocol is not the shortest: the reference strategy beats it by about a third. Either
   plan per-leg heights in `reference_protocol` or call it a simple reference.
4. Bench check 3 on the real rig (first motion test), then the first real nozzle-camera photos, then measure the
   Arducam's real field of view and set it in the simulation.

## 2026-12-02, real-rig checks (reported by Talha)

- PASSED: the printer's position matches where the nozzle really is (bench check 1 in `hardware/README.md`).
- PASSED: travel height minus pin length clears the tube tops by at least 10 mm, and the camera clamp clears the
  frame at the start position (bench check 2).
- NEXT: bench check 3, the first motion test with a hand on the power switch:
  `python hardware/bridge.py --config hardware/rig.json hardware/examples/first_motion_test.json`
  (all moves at Z 170 or higher, 10 mm steps). Confirm X, Y and Z move the right way by the right distances; on the
  MK3S the bed itself moves for Y. Only after that, try `hardware/examples/look_around.json` for the first photos.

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
