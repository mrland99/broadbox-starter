# Colony Picker Mission Control

Mission Control is a local web page that follows a colony-picker run as it happens. It shows each experiment the
agent runs on the robot, lights up the seven protocol steps as the pin reaches them, places every photo from the
camera beside the nozzle on a map of the deck, and speaks each milestone out loud. The morning after, it checks
photos of the two culture tubes and says whether the colonies grew. It can also turn a run into an animated GIF
for the slides.

![The live view during the demo run](media/screenshot_live.png)

## Run the demo in one command

From the repository root:

```
python3 mission-control/app.py --demo
```

Then open http://127.0.0.1:8780 in a browser. If you use uv, the same thing is
`uv run --with pillow python mission-control/app.py --demo`. The app needs Python 3.10 or newer with numpy and
pillow, and nothing else. It listens only on 127.0.0.1, so nobody else on the network can reach it.

The demo replays a recorded run of seven experiments on the simulated deck (the sandbox's `nozzle_camera`
version). It is a scripted story, not an AI agent: the agent looks over the deck from high up, looks closer at the
dish, looks at the tubes and the ethanol box, lowers the pin onto the agar (it stops on contact, which counts as a
crash), dips into each liquid, makes a first full attempt that goes too deep at the second colony, and then runs
the whole protocol: all seven steps, back at the start. It needs no robot, no AI key and no network, so it works
on stage. Add `--loop` to start again by itself 20 seconds after the end.

The recorded run is in `demo_run/lab` and was written by `demo_run.py` with the real sandbox code. To record it
again (for example after the sandbox changes): `uv run --with pillow python mission-control/demo_run.py`.

## What the live page shows

- **The headline**: the newest thing that happened, in one sentence, such as "Colony C04 placed in tube one."
  It turns red for a crash and teal when the protocol is complete. Under it is the agent's reason for the current
  experiment, from `lab/experiments.jsonl`.
- **The seven steps**: pick colony 1, into tube 1, wash in ethanol, pick colony 2, into tube 2, wash again, back at
  the start. Teal means done in this experiment, a pulsing orange ring means the step it is working towards, and
  red means the experiment crashed before that step. The rule is the sandbox's own: a step counts only in order,
  a dip counts only when the pin carries exactly the colony it just picked, and "back at the start" needs the
  first six, no crash, and the nozzle within 1 mm of the start position.
- **The deck map**: the bed with its printed grid, the start position (white square), earlier paths (faint) and
  the current path (orange), with dots where the pin picked (coral), dipped (blue) or washed (teal), and a red
  cross where it crashed. Every camera photo is laid on the map where it was taken, highest photos first so the
  closer ones lie on top, so the map of the deck builds up as the agent looks around. The placement is
  approximate: it uses the camera mount's nominal offset and angle, not the exact ones of each setup.
- **The newest photo** from the camera beside the nozzle, with where the nozzle was.
- **The numbers**: distance travelled, photos, crashes, and the best result so far.
- **The budget strip**: experiments used out of 20 (red for a crash, teal for the one that completed the
  protocol, orange outline for the one playing now), and the moves of the current experiment.
- **What happened**: every announcement, newest first.

## Voice, Slack and desktop alerts

The app speaks short sentences: the first time each step is reached, every crash, the finish, and when 15, 18
and 20 of the 20 experiments are used. "Speak: every step" in the footer makes it speak every step of every
experiment instead.

- **Laptop voice**: macOS `say`, in the background, one sentence at a time. Choose a voice with
  `--voice Samantha` or `MC_VOICE` in `.env`. Start with `--quiet` to keep it silent until you tick "Laptop voice".
- **Browser voice**: tick "Browser voice" to have the browser speak instead (use this on a computer without
  `say`, or when the sound should come from the projector's computer). Use one of the two, or you hear it twice.
- **Mute** silences everything at once.
- **Slack** is optional. Copy `.env.example` to `.env` (git ignores it) and set `SLACK_WEBHOOK_URL` to a Slack
  incoming-webhook address (it must start with `https://hooks.slack.com/`). The same keys can come from the
  environment instead. Without it the app logs "Slack messages are skipped" and carries on. The address is
  never printed, and a message that looks like it holds a key or token is refused. In demo mode nothing goes to
  Slack unless you add `--slack-in-demo`, so rehearsals do not fill the channel.
- **The GIF to Slack**: with `SLACK_BOT_TOKEN` (a bot with the `files:write` scope) and `SLACK_CHANNEL` (a
  channel id, or a user id for a direct message) set, a "Send GIF to Slack" button appears after you make a GIF.
- **Desktop alerts**: macOS notifications for crashes, the finish and growth results. Turn them off with
  `--no-desktop`.

## Point it at a real run

`uv run broadbox serve` puts each run's lab folder at `~/broadbox-trials/<run id>/lab`. BroadBox writes each
experiment as `lab/experiments/NNNN/request.json`, then the photos, then `report.json` last, so the app treats an
experiment as finished when its `report.json` appears.

```
python3 mission-control/app.py --latest                                   # the newest run in ~/broadbox-trials
python3 mission-control/app.py --lab ~/broadbox-trials/<run id>/lab       # a particular run
python3 mission-control/app.py --lab ~/broadbox-trials/<run id> --replay  # also replay what is already there
```

The app checks the folder every second. Experiments already in the folder when it starts are shown at once
without speaking, unless you add `--replay`. Each new experiment is then played move by move (0.45 seconds per
move; change it with `--pace` or the Speed menu) so the voice and the picture keep step.

It reads the report fields of every version of the sandbox: `events`, `crashed_in_move`, `final_position`, and
for the nozzle-camera version `photos: [{move, nozzle, image}]` and `end_photo`. For the image-only version it
shows the top picture.

## The morning check: did the colonies grow?

Open the "Morning check" tab. For each tube, choose a before photo and an after photo (or pick one of the sample
photos), then press "Check growth". The result is spoken, shown, and sent to Slack.

![The morning check on the two pairs of before photos](media/screenshot_morning_check.png)

How it works, in plain words. Each tube is photographed held in front of a white printed page. Clear broth is a
transparent amber filter, so it looks deep amber and the print shows through. When bacteria grow, they scatter
light back before it reaches the page, so the broth looks paler and milky. The check:

1. finds the broth automatically as the most strongly amber upright patch in the photo (white box), or uses a box
   you drag on the photo;
2. measures the middle of the broth (orange box), away from the glass edges, the meniscus and the rounded bottom;
3. uses the bare page beside the tube (cyan boxes) as the white reference, so a warm or a cold lamp gives the same
   numbers;
4. takes the typical (median) colour saturation of the broth after that correction: its "colour depth", about 0.9
   for clear amber broth. The markings printed on the tube cover only a few pixels, so the median ignores them;
5. compares after with before: growth if less than 75 % of the colour depth is kept, no growth above 90 %, and
   "unclear, look by eye" in between.

It also reports how much of the print's fine detail still shows through the broth, as supporting evidence only:
the graduations printed on the tube stay sharp whatever the broth does and move when the tube is turned, so that
number is noisy.

What was tested. The two before photos of each tube were compared with each other, as if one were the after
photo. Both pairs came out "no growth": tube 1 kept 99 % of its colour depth and tube 2 kept 101 %. A simulated
cloudy tube, made by blurring the broth and washing it toward a milky colour ("Test with a simulated cloudy
photo"), came out "growth, yes" with 37 % (tube 1) and 32 % (tube 2) kept. The same check runs from the command
line:

```
python3 mission-control/turbidity.py demo/media/tube1_before_incubation_a.jpg demo/media/tube1_before_incubation_b.jpg
```

**The after photos do not exist yet.** The tubes were photographed before the overnight incubation on
2 December 2026. The 75 % and 90 % thresholds are a first guess until real cloudy tubes are photographed, and the
simulated cloudy photo is a test, not evidence. Its result is labelled as a test and never sent to Slack.

## Make a GIF for the slides

Press "Make GIF for slides" on the live page, or from the command line:

```
python3 mission-control/app.py --demo --export-gif
python3 mission-control/app.py --lab ~/broadbox-trials/<run id>/lab --export-gif
```

The GIF (1280 by 720, about 4 MB, about 75 frames for the demo) is saved in `mission-control/exports/`. It shows
the steps, the deck map with the photos, the newest photo and the sentence of the moment, move by move. A copy
of the demo's GIF is kept in git as `media/demo_run.gif`.

## Files

| File | What it does |
|---|---|
| `app.py` | The web server, the folder watcher, the move-by-move replay and the announcements |
| `protocol.py` | Reads a lab folder; the seven steps, following the sandbox's own rule; the sentences |
| `runstate.py` | What the screen shows at one moment, shared by the page and the GIF |
| `notify.py` | Laptop voice, Slack (webhook and file upload) and macOS alerts |
| `turbidity.py` | The morning check |
| `render_gif.py` | The GIF |
| `demo_run.py` | Records the demo run with the real sandbox |
| `static/` | The page |
| `demo_run/lab` | The recorded demo run |
| `media/` | The demo GIF and two screenshots |

## What is not done

- It has not yet followed a real agent's run. The live mode was tested by copying the demo's experiments into a
  folder one by one while the app watched it.
- No after-incubation tube photos exist yet, so the growth thresholds are not calibrated (see above).
- Slack was tested only against a local stand-in for the webhook, not a real workspace. The GIF upload to Slack
  (bot token) has not been tried at all.
- The browser voice was not heard in testing (the page was tested in a headless browser); the laptop voice was
  tested by saving `say` to a sound file.
- Photos are placed on the map with the camera mount's nominal offset and angle, so neighbouring photos do not
  line up exactly. Tall things (the tubes and the rack) look larger than their footprint, because the map is drawn
  for the bed's height.
- The app does not start the agent or the robot. It only watches the lab folder that BroadBox writes.
