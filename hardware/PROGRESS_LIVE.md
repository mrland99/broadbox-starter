# Hardware bridge: live progress

Updated 2026-12-02 03:25 EST (assistant building the real-printer bridge for Talha).

## Done
- Read the nozzle_camera simulation: instructions-nozzle-camera.md, sandbox.json (request and report schemas) and
  oracle() in sandbox.py, plus the lab folder layout written by mission-control/demo_run.py.

## Running
- Installing pyserial, opencv-python-headless, jsonschema and pytest into /Users/trehman/broadbox/.venv.

## Next step
- Write printer.py, camera.py, bridge.py, calibrate.py, then the tests and the README.

## Update 03:50 EST
- Written: printer.py (driver, limits, safe travel, dry-run fake firmware, M112 on Ctrl-C, optional M119 touch),
  camera.py (UVC capture with buffer flush and sharpness-based focus settle, FakeCamera, --list), calibrate.py
  (Hough grid lines, red pin-tip marker, scale from two photos), bridge.py (run_experiment, CLI, localhost server),
  rig.example.json, examples/look_around.json and examples/first_motion_test.json.
- Next: tests in hardware/tests, then README.md.

## Update 03:45 EST: done
- Tests: 44 pass in hardware/tests (no printer, no camera opened; fake firmware and fake camera only). The
  dry-run report validates against the simulation's report_schema; requests that break a rule are refused before
  anything is sent; the touch-switch path, printer errors, an unplugged cable, a camera failure, leaving the home
  position at Y -4 and the localhost server are covered.
- Safety default changed while writing: travel height 180 mm (not 150), because tube tops plus a 40 mm pin
  could reach 150.
- README.md written: commands, safety rules, bench checklist, mapping to the simulation, what is untested.
- Nothing live has been run. Next step belongs to the team at the bench: follow the README checklist.
