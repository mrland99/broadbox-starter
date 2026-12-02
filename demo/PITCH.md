# Colony Picker: the 3-minute pitch (team E. Colinator)

One idea to carry the whole talk: **an AI agent turns a few-hundred-dollar 3D printer into a colony picker, using
only a camera that rides beside the nozzle, and we measured whether it worked.**

Everything shown below is in the repository on branch `talha/nozzle-camera`. Open `demo/site/index.html` in Chrome
before you start, and have `demo/README.md` open on GitHub as the fallback (its GIFs play there too).

## The talk, with timings

| Time | Say | Show |
|---|---|---|
| 0:00 to 0:25 | "Colony pickers cost tens of thousands of dollars. This is a Prusa 3D printer with a steel pin under the nozzle. Here it is picking a colony, dipping it into a tube, rinsing in ethanol and going home." | `demo/media/prototype_runs_synced.gif` (two real runs, side by side, step by step) |
| 0:25 to 0:45 | "The hard part is not moving; it is knowing where everything is. A millimetre off and you miss the colony or hit the tube. So we built a sandbox where an AI agent has to work that out by experiment." | Page section "The question" (the side drawing of the rig) |
| 0:45 to 1:15 | "Our new version has no overhead camera. The agent's only eye is a camera clamped beside the nozzle, at a position and angle it is never told. It has to move the nozzle to look around, and its photos lie: tall tubes lean outward." Drive the nozzle live, then tick "Show only what the agent knows". | The live explorer at the top of the page |
| 1:15 to 1:50 | "We gave a real AI agent, Claude Sonnet 5.5, a deck it had never seen. It worked out from the printed grid that the camera is turned 90 degrees and sits about 30 mm in front of the nozzle, measured every height by touch, and handed in a protocol: both colonies picked, each into its own tube, rinsed in between, no crash. And it still works on all 16 hidden copies of the deck with real-rig errors. Seven experiments, with photos costing credits." | Page section "A real AI agent, driving the nozzle camera" (GIF of every photo it took) |
| 1:50 to 2:15 | "Is that good? Our scoreboard says what success is worth. A program we wrote solves 20 of 20 decks in two experiments. Every shortcut, guessing the layout or ignoring heights, fails on all 20. The agent's route, about 1,184 mm, is close to what our program achieves (1,075 to 1,161 mm on the bench decks), although on a different deck, so it is not a head-to-head comparison." | Page section "Scoreboard" |
| 2:15 to 2:40 | "And it does not stop at the simulation. The same request format drives the real printer and the real camera, with safety limits in code, and a dashboard announces each step out loud and on Slack. The real test is biology: these tubes were clear last night; a cloudy tube this morning means the pick worked." | Mission Control (`--demo`), then the tube photos (before and after) |
| 2:40 to 3:00 | "What this shows: an agent can calibrate an unknown camera and plan a seven-step protocol from its own observations. What it does not show yet: that the real robot picks reliably every time. That is the next experiment, and the bench is ready for it." | Page section "What success would and would not show" |

## Live demo order, each with a fallback

1. Showcase page explorer: drag the nozzle over the dish, lower it with Q, take two photos with P, tick "Show only
   what the agent knows". Fallback: `demo/media/sim_nozzle_camera_scan.gif`.
2. Mission Control: `uv run --with pillow python mission-control/app.py --demo`, open http://127.0.0.1:8780 and
   let it announce the steps. Fallback: `mission-control/media/demo_run.gif`.
3. Morning check: Mission Control's "Morning check" tab with this morning's tube photos. Fallback: say the result.

## Lines for the hard questions

- **"Did the agent actually succeed?"** Its protocol ran without a crash and completed all seven steps in
  experiment 11, but our trial setup gave it no tool to write the answer file, so it never formally handed it in.
  We say that on the page.
- **"Is the simulation realistic?"** It is deliberately simplified: flat colours, a perfect lens, and a pick that
  is pure geometry. We list every simplification in the specification. The hardware bridge exists so the same
  agent can be checked on the real rig.
- **"How is this different from ProtoCopilot?"** ProtoCopilot watches a video afterwards and says whether each step
  happened. Our agent acts: it decides where to look, builds its own map, runs the robot, and its success is
  measured against a hidden ground truth and, on the bench, by whether bacteria grow in the tube. Our Step Verifier also checks each step from the robot's own camera: on 48 frames
  scored against physical ground truth, the vision judge never passed a faulty step (0 of 30), where ProtoCopilot
  reports a mean IoU of 0.28 on 4 hand-labelled videos.
- **"Who did what?"** Max, Meril and Talha: the rig, the original sandbox (heights given, image only), and the
  nozzle-camera version with its agent trials, dashboard and hardware bridge.

## Numbers to quote (and where they come from)

- Scripted strategy: 20 of 20 simulated decks, 2 experiments each, mean 1,111 mm of travel (local bench).
- Reference answer planned on the true deck: mean 1,125 mm over the same 20 decks.
- Shortcuts (guess the layout; treat everything as flat): 0 of 20.
- Claude Sonnet 5.5 (scored trial): handed in, all seven steps, no crash, pure tubes, works on all 16 hidden deck
  copies; 7 experiments, 8.5 of 10 credits, 21 moves, 1,270 mm. A second run on another deck: 1,090 mm, 7
  experiments, robust on 14 of 16 copies.
- Claude Sonnet 5 (first trial): a crash-free full protocol in experiment 11 (17 moves, about 1,184 mm), not handed in.
- The simulation numbers use a stand-in for the hidden settings, estimated from our videos.
