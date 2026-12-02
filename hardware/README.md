# Running the agent on the real colony picker

This folder connects the colony-picking agent to the real Prusa i3 MK3S. The agent sends the same experiment it
sends to the simulation (a list of nozzle positions, some marked for a photo). The bridge moves the real printer
through those positions, takes photos with the USB camera clamped beside the nozzle, and returns a report in the
same format as the simulation's nozzle_camera version. Every experiment is saved in a run folder, one numbered
folder per experiment, laid out exactly like the simulation's lab folders.

**Nothing here has been tried on the real printer or the real camera yet.** It was written and tested on a laptop
with no printer and no camera connected. The tests use a fake printer that answers like the Prusa firmware and a
fake camera that draws a synthetic view. The first live run must follow the checklist below.

## Files

| File | What it does |
|---|---|
| `printer.py` | Talks to the printer over USB: sends one G-code line at a time and waits for "ok", moves in absolute mm, waits for each move to finish (M400), reads the position (M114). Holds all the safety rules. |
| `camera.py` | Takes a photo with the USB camera: drops stale frames, waits for autofocus to settle, resizes, returns a PNG. Also lists cameras and holds the fake camera used in tests. |
| `bridge.py` | Runs one experiment and writes the report. Also serves experiments to the agent over a local web address. |
| `calibrate.py` | Finds grid lines, a red pin-tip marker, and the photo scale (pixels per mm) in real photos. |
| `rig.example.json` | The settings template. Copy it to `rig.json` and fill it in at the bench. |
| `examples/` | Two safe requests: `first_motion_test.json` (small moves near the start, all at Z 170 or higher) and `look_around.json` (six photos over the deck from Z 180). |
| `tests/test_hardware.py` | 44 tests that need no hardware. |

## Install

Run these from the `nozzle-cam` folder. The team's shared environment is `/Users/trehman/broadbox/.venv`; on
another laptop, make any Python 3.10+ environment.

```
uv pip install --python /Users/trehman/broadbox/.venv/bin/python -r hardware/requirements.txt
/Users/trehman/broadbox/.venv/bin/python -m pytest -p no:cacheprovider hardware/tests -q --rootdir hardware
```

Below, `python` means that environment's Python.

## Commands

All commands run from the `nozzle-cam` folder.

| What | Command |
|---|---|
| List serial ports (the MK3S shows up as `/dev/cu.usbmodem...` on a Mac, `/dev/ttyACM0` on Linux) | `python hardware/printer.py --list-ports` |
| List cameras without opening them (Mac) | `python hardware/camera.py --list` |
| Find which camera index is the Arducam (opens each camera briefly) | `python hardware/camera.py --list --probe` |
| Take one test photo | `python hardware/camera.py --index 1 --snap hardware/runs/snap.png` |
| Read the printer's position | `python hardware/printer.py --config hardware/rig.json --where` |
| Read the endstops (for touch wiring) | `python hardware/printer.py --config hardware/rig.json --endstops` |
| Move the nozzle (safe travel rules apply) | `python hardware/printer.py --config hardware/rig.json --goto 230 105 180` |
| Tell the printer where the nozzle is, after measuring it by hand (moves nothing) | `python hardware/printer.py --config hardware/rig.json --set-position 240 105 180` |
| Home (read the warning first; pin removed) | `python hardware/printer.py --config hardware/rig.json --home` |
| Dry run of an experiment (no printer, fake camera, prints the G-code) | `python hardware/bridge.py --dry-run hardware/examples/look_around.json` |
| Live experiment | `python hardware/bridge.py --config hardware/rig.json hardware/examples/first_motion_test.json` |
| Live, but synthetic photos (to test motion only) | `python hardware/bridge.py --config hardware/rig.json --fake-camera hardware/examples/first_motion_test.json` |
| Serve experiments to the agent, dry | `python hardware/bridge.py --serve --dry-run` |
| Serve experiments to the agent, live | `python hardware/bridge.py --serve --config hardware/rig.json` |
| Find grid lines and the red marker in a photo | `python hardware/calibrate.py lines photo.png --out annotated.png` |
| Measure the photo scale from two photos taken 10 mm apart in X | `python hardware/calibrate.py scale a.png b.png --dx 10 --dy 0` |

Live runs write to `hardware/runs/live/lab/experiments/NNNN/` and dry runs to `hardware/runs/dry/...`. Use
`--root <folder>` to choose another run folder. Every live start prints the printer's position and the safety
settings and waits for you to type `yes`.

## The safety rules

These are enforced in code before anything is sent to the printer.

1. **The printer is never homed automatically.** Homing the MK3S lowers the nozzle to about 1 mm above the sheet
   to probe it. The pin hangs 20 to 40 mm below the nozzle, so it would hit the sheet first. Homing needs the
   `--home` flag, prints a warning and asks you to type `yes`.
2. **Soft limits.** X must be 0 to 250 mm, Y 0 to 210 mm, and Z at most 200 mm. Anything outside is refused.
3. **A Z floor.** Any nozzle Z below `z_floor_mm` is refused. It is 100 mm until you change it, which keeps a
   40 mm pin at least 60 mm above the sheet. Lower it only after you have measured the deck. If you set
   `pin_length_mm`, Z below the pin length plus 1 mm is always refused, because the tip would reach the sheet.
4. **Safe travel height.** Before any sideways move, the nozzle rises to `travel_z_mm` (180 mm by default), moves
   across at that height, and then goes straight down to the target. Dips are therefore always vertical.
5. **Slow, capped speeds.** Sideways moves run at 1200 mm/min (20 mm/s) and vertical moves at 300 mm/min
   (5 mm/s). Speeds above 3000 and 600 mm/min are capped.
6. **A refused experiment moves nothing.** The whole request is checked first. If any one move breaks a rule, the
   bridge refuses the request, sends nothing, and writes no experiment folder.
7. **Emergency stop.** Ctrl-C sends M112, which halts the printer firmware. After that the printer must be reset
   (power switch or the reset button) and the bridge restarted. M112 is best effort, so **a hand on the power
   switch is the real emergency stop.**
8. **Errors stop the run.** If the printer answers with an error, or does not answer "ok" in time, the bridge
   sends M112, records the error as an event, takes the end photo, writes the report, and refuses further moves.

## First live run: the checklist at the bench

Do these in order. Two people: one at the laptop, one with a hand on the printer's power switch.

1. **Measure the pin.** Measure from the nozzle tip to the pin tip, in mm, with the pin hanging free. Put it in
   `rig.json` as `pin_length_mm`.
2. **Mount the camera.** Clamp the Arducam beside the nozzle, looking straight down. Its lowest point must be
   higher than the pin tip, and the clamp must clear the frame when the carriage goes to X 240 (the start
   position is X 240, Y 105). Run `python hardware/camera.py --list --probe` to find its index; on a laptop,
   index 0 is usually the laptop's own camera. Put the index in `rig.json` as `camera_index`. Take a test photo
   with `--snap` and look at it.
3. **Measure the tallest thing on the deck.** That is probably the top of a culture tube in its holder. The
   travel height must clear it with the pin: `travel_z_mm` must be at least (tallest height + pin length +
   10 mm). If 180 mm is not enough, raise it (at most 200).
4. **Give the printer a correct position.** The bridge trusts the printer's coordinates, and they are only right
   after homing. Choose one way:
   - **Pin removed (best).** Take the pin off. Home from the printer's own menu (or `printer.py --home`). Raise
     the nozzle to Z 180 from the menu, or with `printer.py --goto 240 105 180`. Put the pin back. Leave the
     printer switched on and never choose "Disable steppers" from its menu, or the position is lost.
   - **Pin cannot be removed.** Raise the nozzle high from the printer's menu (Move axis, Z). Home only X and Y
     with `printer.py --home --home-axes XY`. Measure the height of the nozzle tip above the sheet with a ruler,
     read X and Y with `--where`, and declare the position with `printer.py --set-position X Y Z`.
5. **Connect and check the position.** Plug in the USB cable, run `python hardware/printer.py --list-ports`,
   put the port in `rig.json`, then run `--where`. The position printed must match where the nozzle really is.
6. **Dry run the request you will send.**
   `python hardware/bridge.py --config hardware/rig.json --dry-run hardware/examples/first_motion_test.json`.
   Read the G-code it prints.
7. **First live run, small and high.**
   `python hardware/bridge.py --config hardware/rig.json hardware/examples/first_motion_test.json`. Type `yes`
   with a hand on the power switch. The nozzle should go to the start position, move 10 mm left, then 10 mm
   nearer the front of the bed (on the MK3S the bed itself moves for Y, so the bed moves backward), then 10 mm
   down, and come back, taking three photos and an end photo. Check that the photos show the deck
   and that the directions on the printer match the numbers.
8. **Look around.** Run `hardware/examples/look_around.json` (six photos from Z 180).
9. **Measure heights before going lower.** From the photos and a ruler, find the agar surface height and the
   liquid levels. The pin tip touches the agar when the nozzle Z equals the agar height plus the pin length. Set
   `z_floor_mm` about 2 mm below the lowest nozzle Z the protocol needs, never lower. Then approach the agar
   in small vertical steps (for example 5 mm, then 1 mm), with a photo at each step.
10. **Then start the agent** with `--serve` (below).

## How it maps onto the simulation

The request is identical: `{"moves": [{"x", "y", "z", "photo"?}, ...]}`, 1 to 40 moves, printer mm, z is the
nozzle height. The report has the same fields as the simulation's nozzle_camera report and passes the same
`report_schema` from `sandboxes/colony-picker/sandbox.json` (tested):

| Field | In the simulation | On the real rig |
|---|---|---|
| `events` | agar touched, colony picked, liquid or ethanol entered, each with the nozzle Z | Empty unless a touch switch is wired (see below). Operator stops and printer errors are also reported here. |
| `crashed_in_move` | the move where the pin hit something solid | the move where the touch switch closed, the operator pressed Ctrl-C, or the printer reported an error; otherwise null |
| `final_position` | where the nozzle ended | the printer's own reading (M114) after the last move |
| `photos` | one per move marked photo, at most 12, with the move, the nozzle position and the PNG path | the same; the photo is taken after the move has finished (M400) and the carriage has rested `settle_s` seconds |
| `end_photo` | a photo where the nozzle ended | the same, always taken, even after an error |

Image paths are relative to the run folder, for example `lab/experiments/0003/photo_move01.png`, as in the
simulation's lab folders. Each experiment folder holds `request.json`, the PNGs, `hardware.json` and, written
last, `report.json`. `experiments.jsonl` in `lab/` gets one line per experiment with the request, the rationale
and the report, as in the simulation. `hardware.json` holds what the report format has no room for: every G-code
line sent with its time, the real path (with the lifts to the travel height), the nozzle travel in mm, the camera
settings, and what was sensed.

What is different from the simulation:

- **Paths.** The simulation moves in straight lines, including diagonals at low height. The real rig rises to the
  travel height before every sideways move. A protocol that relies on low sideways moves runs differently here.
  The travel distance in `hardware.json` counts the real path.
- **Start.** Each experiment first moves to the start position (240, 105, 180), as each simulated experiment
  starts there. Change `start_mm` in `rig.json` if the deck needs another one.
- **Photos.** The real photos are 960 x 540 pixels by default (the camera's 1920 x 1080, halved), not the
  simulation's 800 x 600. The colours are real colours, not the simulation's flat colours. `/describe` tells the
  agent the real size.
- **Nothing is sensed by default** (next section).

## What is and is not sensed

Without extra wiring, **the real rig senses nothing**: not a touch on the agar, not a colony pick, not entry into
a liquid, and not a crash. The report's `events` stay empty and the photos are the only feedback. A missed or
deep dip is seen only in the photos, or by the people at the bench.

If the team wires a switch to the pin (for example, the floating pin closing a contact when it is pushed up) and
connects it to a spare endstop input on the printer's board, set `touch_endstop` in `rig.json` to that input's
name as `--endstops` prints it (for example `x_max`). Then every downward move goes in small steps
(`touch_step_mm`, 0.5 mm by default) with an endstop reading after each step. The first step where the switch
reads TRIGGERED stops the run. The report gets the event "the pin tip touched something (touch switch closed)"
with the nozzle Z at that step, and `crashed_in_move` is that move, because a switch cannot tell agar from
plastic. Liquids are never sensed. This wiring and the M119 reading on the MK3S firmware are untested.

## Calibration

The simulation's colour rules do not hold on real photos, so `calibrate.py` uses shapes:

- **Grid lines.** `calibrate.py lines` finds straight lines by edge detection and a Hough transform, groups them
  into two perpendicular families and gives their crossings in pixels. The smooth PEI sheet has no printed grid
  of its own: draw or tape thin lines at known X and Y (for example X = 50, 100, 150 and Y = 55, 105, 155).
- **Pin tip.** A steel pin tip is grey and hard to find in a photo. **Paint the tip bright red** (nail polish
  works). `calibrate.py marker` then finds it. Because the camera and the pin both ride on the carriage, the tip
  appears at the same pixel in every photo, as long as the pin hangs straight, so this is measured once.
- **Scale.** `calibrate.py scale` compares two photos of the same flat area taken with the nozzle moved a known
  distance (for example 10 mm in X) at the same Z. It returns pixels per mm and the camera's turn. The scale
  holds only for the height photographed: photograph the agar to get the agar's scale. Things higher up look
  bigger.

These were tested only on the fake camera's synthetic photos. Thresholds (edge strength, red colour range) will
probably need tuning on the first real photos.

## Giving the bridge to the agent

`python hardware/bridge.py --serve --config hardware/rig.json` serves on `http://127.0.0.1:8765`, reachable only
from this laptop. One experiment runs at a time.

| Endpoint | What it does |
|---|---|
| `GET /describe` | The start position, grid lines, pin length, limits, photo size and what is sensed: the facts the simulation's describe tool gives, plus the rig's rules. |
| `POST /experiment` | Body: the request, or `{"request": {...}, "rationale": "why"}`. Returns the report. A request that breaks a rule returns status 400 with `{"refused": "..."}` and moves nothing. |
| `GET /status` | Whether an experiment is running, how many ran, and whether the printer needs a reset. |
| `GET /files/<path>` | A file in the run folder, for example `/files/lab/experiments/0001/photo_end.png`. |

Example from a terminal:

```
curl -s http://127.0.0.1:8765/describe
curl -s -X POST http://127.0.0.1:8765/experiment -H 'Content-Type: application/json' \
     -d @hardware/examples/first_motion_test.json
```

An agent with a shell can use these two calls as its describe and experiment tools and read the photos from the
paths in the report under the run folder (`hardware/runs/live`). Mission control can read the same run folder.
While idle, the server asks the printer for its position every 30 seconds so the firmware does not switch the
motors off; this is best effort and untested.

## What is untested

Everything live. No printer and no camera were connected while this was written. In particular:

- The serial conversation with the real MK3S firmware: the "start" message at connect, "ok" after every line,
  "busy" during long moves, the M114 and M119 reply formats, and whether the firmware accepts moves when it has
  not been homed since power-on.
- Whether the motors stay on between experiments (the firmware may switch them off after a few idle minutes,
  which loses the position).
- The real camera: its index, whether OpenCV gets 1920 x 1080 from it on macOS, how long autofocus takes, and
  whether the autofocus and fixed-focus settings are accepted (on macOS they are usually ignored).
- The calibration helpers on real photos.
- The touch switch.
- M112 on Ctrl-C.

## The three things to check before the first live run

1. **The printer's position is right.** It must be homed with the pin off (or set by hand after measuring), and
   `printer.py --where` must match where the nozzle really is. Every safety rule is in printer coordinates, so a
   wrong position makes all of them wrong.
2. **The travel height clears everything with the pin.** Measure the tallest thing on the deck (the tube tops)
   and confirm that travel height minus pin length is at least 10 mm above it, and that the camera clamp is
   above the pin tip and clears the frame at X 240.
3. **The directions match.** On the first small run (`first_motion_test.json`), with a hand on the power switch,
   check that a lower X puts the nozzle further left, a lower Y puts it nearer the front edge of the bed (the bed
   moves backward), and a lower Z moves it down, by the distances asked.
