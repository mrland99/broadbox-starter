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

## The HTML pages

- **Showcase page**, `demo/site/index.html`: drive the nozzle yourself and see what the agent sees; the question,
  how it works, the three versions, key facts, the scoreboard and the bench. Screenshot:

  ![Showcase page](site/screens/desktop-hero.png)

- **Mission control**, `mission-control/` (run `uv run --with pillow python mission-control/app.py --demo`, then open
  http://127.0.0.1:8780): the live run with the seven steps, camera photos, the deck map, spoken and Slack
  notifications, the morning-after tube check, and GIF export.

  ![Mission control](../mission-control/media/demo_run.gif)

## Status

See [TEAM_STATUS.md](TEAM_STATUS.md) for what is done, what is running and what to do next.
