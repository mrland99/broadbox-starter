# Colony Picker: demo materials (team E. Colinator)

Everything for the presentation and the live demo, on branch `talha/nozzle-camera`. GitHub shows this page with the
GIFs playing; the HTML pages open in a browser from a local checkout (`open demo/site/index.html`).

## The real rig

Two runs side by side, aligned step by step (pick, tube, ethanol, home; step times read by eye):

![Two real runs, synchronised](media/prototype_runs_synced.gif)

The two runs on their own (sped up 10 times):

| Run 1 | Run 2 |
|---|---|
| ![The real colony picker, run 1](media/prototype_run1_10x.gif) | ![The real colony picker, run 2](media/prototype_run2_10x.gif) |

The two culture tubes before the overnight incubation. The print behind the tube is readable, so the broth is
clear; a cloudy tube tomorrow means the pick worked.

| Tube 1 | Tube 2 |
|---|---|
| ![Tube 1 before incubation](media/tube1_before_incubation_a.jpg) | ![Tube 2 before incubation](media/tube2_before_incubation_a.jpg) |

## The nozzle-camera version in the simulation

First the camera explores the deck, then the protocol runs in its real order (pick, tube T1, ethanol rinse,
pick another, tube T2, rinse, home). Left: the deck from above with the camera's view (cyan). Right: what the
camera beside the nozzle sees. Bottom: the seven protocol steps.

![The nozzle camera discovering the deck](media/sim_nozzle_camera_scan.gif)

## A real AI agent playing the nozzle-camera sandbox (Day 2)

**Scored trial:** Claude Sonnet 5.5, on a hidden deck, handed in a protocol that BroadBox scored as a success: all
seven steps, no crash, pure tubes, and robust on all 16 hidden copies of the deck (7 experiments, 8.5 of 10 credits,
21 moves, 1,270 mm). Its notebook and answer are in `trials/sonnet55_scored/`. A second run on another hidden deck
also succeeded (1,090 mm, 7 experiments, robust on 14 of 16 copies; `trials/sonnet55_scored_trial2/`). Rough looks, not
official scores.

![Every photo the agent took in its scored trial](trials/sonnet55_scored/agent_camera_photos.gif)

**First trial** (Claude Sonnet 5, before photo costs and the robustness rule):

Claude Sonnet 5 on a hidden deck it had never seen, using only the sandbox's tools. Every photo it chose to take:

![Every photo the agent took](trials/sonnet5_nozzle_camera/agent_camera_photos.gif)

It calibrated the camera from the printed grid (picture turned 90 degrees, camera about 27 mm in front of the
nozzle), crashed once into the tube rack and raised its travel height, measured heights by touch, and in
experiment 11 replayed a full protocol with no crash: colony C01 into T1, ethanol, colony C02 into T2, ethanol, back
to the start (17 moves, about 1,184 mm). Our trial setup gave it no way to write the answer file, so it was never
formally handed in; this is a rough look, never an official score. Its notebook is in
`trials/sonnet5_nozzle_camera/notebook.md`. A second trial with OpenAI Codex stopped after 5 experiments when its
account hit a spending cap.

## Step Verifier: did each step really happen?

`mission-control/verify.py` judges each protocol step from the robot's own nozzle-camera frame, and
`mission-control/verifybench.html` scores it on 48 simulated frames (half of them faulty) against physical ground
truth: the simulation replays the move and reports whether the pick, the dip or the rinse really happened.

| Judge | Right | Faulty steps passed as done | Time per frame |
|---|---|---|---|
| Colour rules (no AI) | 85% | 2 of 30 | 0.1 s |
| Claude Sonnet (vision) | 79% | 0 of 30 | 5.7 s |

Both are careful: when unsure they say amber rather than green. Neither can see from above whether a tip inside a
tube reached the liquid; that needs a touch sensor or the morning-after tube check.

## Overnight BroadBox runs (version 1 of our sandbox)

All 31 overnight runs, experiment by experiment: shade = how many of the seven protocol steps that experiment reached,
cross = crashed, number = the distance of the protocol handed in. 116 of 256 experiments crashed (45%); one run
(Claude Opus 5.5, max effort, heights given) handed in a protocol it never ran in full.

![Overnight runs, experiment by experiment](media/overnight_runs_steps_map.png)

Handed-in distance against experiments used, for every scored run, beside our own nozzle-camera trials:

![Distance and experiments for all runs](media/agent_runs_distance_experiments.png)

Each run's notebook and experiment log are in `overnight_runs/` (the 360 MB transcripts stay with the organizers and on
Talha's laptop). Rebuild the figures with `uv run --with pillow python demo/overnight_runs.py` then
`uv run --with matplotlib python demo/plot_overnight_runs.py` and `demo/plot_runs.py`.

## The HTML pages

- **Showcase page**, `demo/site/index.html`: drive the nozzle yourself and see what the agent sees; the question,
  how it works, the three versions, key facts, the scoreboard and the bench. Screenshot:

  ![Showcase page](site/screens/desktop-hero.png)

- **Mission control**, `mission-control/` (run `uv run --with pillow python mission-control/app.py --demo`, then open
  http://127.0.0.1:8780): the live run with the seven steps, camera photos, the deck map, spoken and Slack
  notifications, the morning-after tube check, and GIF export.

  ![Mission control](../mission-control/media/demo_run.gif)

## Status

The 3-minute pitch, with the GIFs in order and answers to hard questions: [PITCH.md](PITCH.md). See [TEAM_STATUS.md](TEAM_STATUS.md) for what is done, what is running and what to do next.

## Pitch deck

Open `demo/pitch_deck/index.html` in a browser. Use the arrow keys or the space bar to move between slides, `f` for full screen, and print to PDF for a 16 by 9 inch copy of every slide.
