"""Tests that need no printer and no camera. Run from the nozzle-cam folder:

    /Users/trehman/broadbox/.venv/bin/python -m pytest -p no:cacheprovider hardware/tests -q

Every file a test writes goes under hardware/runs/tests/<time stamp>/ (nothing is deleted)."""

from __future__ import annotations

import io
import json
import math
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

HW = Path(__file__).resolve().parents[1]
REPO = HW.parent
sys.path.insert(0, str(HW))

import bridge  # noqa: E402
import calibrate  # noqa: E402
import camera  # noqa: E402
import printer  # noqa: E402
from printer import DryRunTransport, LimitError, Printer, RigConfig  # noqa: E402

SANDBOX_JSON = REPO / "sandboxes" / "colony-picker" / "sandbox.json"
STAMP = time.strftime("%Y%m%d-%H%M%S")


@pytest.fixture
def outdir(request):
    d = HW / "runs" / "tests" / STAMP / request.node.name
    d.mkdir(parents=True, exist_ok=True)
    return d


def schemas():
    exp = json.loads(SANDBOX_JSON.read_text())["experiment"]
    return exp["request_schema"], exp["report_schema"]


def quiet(*_a, **_k):
    pass


def dry_printer(cfg=None, **transport_kw):
    cfg = cfg or RigConfig()
    t = DryRunTransport(start=cfg.start_mm, echo=None, **transport_kw)
    pr = Printer(cfg, dry_run=True, transport=t, log=quiet)
    pr.connect()
    return pr, t


def g1_lines(t):
    out = []
    for line in t.sent:
        if line.startswith("G1"):
            vals = {w[0]: float(w[1:]) for w in line.split()[1:]}
            out.append(vals)
    return out


# ---------------------------------------------------------------------------------------------------------------
# G-code text, limits, path planning
# ---------------------------------------------------------------------------------------------------------------

def test_g1_format():
    assert printer.g1(10, 20.5, 150, 1200) == "G1 X10.000 Y20.500 Z150.000 F1200"


def test_feedrate_caps():
    cfg = RigConfig(feed_xy=99999, feed_z=99999)
    assert printer.feed_for(cfg, (0, 0, 150), (10, 0, 150)) == cfg.max_feed_xy
    assert printer.feed_for(cfg, (0, 0, 150), (0, 0, 140)) == cfg.max_feed_z
    assert printer.feed_for(cfg, (0, 0, 150), (5, 5, 140)) == cfg.max_feed_z     # anything moving Z is slow


@pytest.mark.parametrize("pos", [(-1, 100, 150), (251, 100, 150), (100, -0.1, 150), (100, 211, 150),
                                 (100, 100, 201), (100, 100, 99.9), (float("nan"), 100, 150), (True, 100, 150)])
def test_soft_limits_refuse(pos):
    with pytest.raises(LimitError):
        printer.check_position(RigConfig(), *pos)


def test_soft_limits_accept_edges():
    cfg = RigConfig()
    for pos in [(0, 0, 100), (250, 210, 200), (125, 105, 150)]:
        printer.check_position(cfg, *pos)


def test_pin_length_raises_floor():
    cfg = RigConfig(z_floor_mm=10, travel_z_mm=150, pin_length_mm=35)
    assert cfg.effective_z_floor() == 36
    with pytest.raises(LimitError, match="pin length"):
        printer.check_position(cfg, 100, 100, 35.5)
    printer.check_position(cfg, 100, 100, 36)


def test_config_refuses_bad_settings(outdir):
    with pytest.raises(ValueError):
        RigConfig(travel_z_mm=50).check()                 # travel height under the 100 mm floor
    with pytest.raises(ValueError):
        RigConfig(start_mm=[240, 105, 20]).check()        # start under the floor
    bad = outdir / "rig.json"
    bad.write_text(json.dumps({"port": "x", "z_flor_mm": 3}))
    with pytest.raises(ValueError, match="unknown settings"):
        RigConfig.load(bad)


def test_example_config_loads():
    cfg = RigConfig.load(HW / "rig.example.json")
    cfg.check()
    assert cfg.camera_index is None and cfg.z_floor_mm == 100


def test_plan_lifts_before_sideways_moves():
    cfg = RigConfig(z_floor_mm=40, travel_z_mm=150)
    # low -> low elsewhere: up, across, down
    assert printer.plan_segments(cfg, (10, 10, 50), (100, 50, 60)) == [(10, 10, 150), (100, 50, 150), (100, 50, 60)]
    # straight down: one segment, no lift
    assert printer.plan_segments(cfg, (100, 50, 150), (100, 50, 60)) == [(100, 50, 60)]
    # both above travel height: across at the higher Z
    assert printer.plan_segments(cfg, (10, 10, 180), (100, 50, 160)) == [(100, 50, 180), (100, 50, 160)]
    assert printer.plan_segments(cfg, (10, 10, 160), (100, 50, 180)) == [(10, 10, 180), (100, 50, 180)]
    # no move at all
    assert printer.plan_segments(cfg, (1, 2, 160), (1, 2, 160)) == []
    # safe travel off: straight line as in the simulation
    cfg.safe_travel = False
    assert printer.plan_segments(cfg, (10, 10, 50), (100, 50, 60)) == [(100, 50, 60)]


def test_parse_m114_and_m119():
    assert printer.parse_m114(["X:10.00 Y:20.50 Z:30.25 E:0.00 Count X: 10.00 Y:20.50 Z:30.25"]) == (10.0, 20.5, 30.25)
    assert printer.parse_m114(["echo:busy"]) is None
    st = printer.parse_m119(["Reporting endstop status", "x_min: open", "z_min: TRIGGERED"])
    assert st == {"x_min": False, "z_min": True}


# ---------------------------------------------------------------------------------------------------------------
# Printer over the fake firmware
# ---------------------------------------------------------------------------------------------------------------

def test_connect_sends_setup_and_never_homes():
    pr, t = dry_printer()
    assert t.sent[:3] == ["M110 N0", "G90", "M83"]
    assert pr.pos == (240.0, 105.0, 180.0)
    pr.move_to(100, 100, 150)
    assert not any(line.startswith("G28") for line in t.sent)
    assert t.sent.count("M400") >= 1


def test_move_waits_for_each_segment():
    cfg = RigConfig(z_floor_mm=40)
    pr, t = dry_printer(cfg)
    pr.move_to(100, 100, 60)
    # each G1 is followed by M400 before the next G1
    idx = [i for i, line in enumerate(t.sent) if line.startswith("G1")]
    for i in idx:
        assert t.sent[i + 1] == "M400"
    assert pr.pos == (100.0, 100.0, 60.0)


def test_can_leave_the_home_position():
    # After homing X and Y the MK3S reports Y -4, outside the soft limits; a straight rise and the move away work.
    cfg = RigConfig()
    pr, t = dry_printer(cfg)
    pr.set_position(0, -4, 0.2)
    pr.move_to(240, 105, 180)
    assert pr.pos == (240.0, 105.0, 180.0)
    assert [g["Y"] for g in g1_lines(t)] == [-4.0, 105.0]          # rise in place, then across at Z 180
    with pytest.raises(LimitError):
        pr.move_to(240, -4, 180)                                   # going back outside is refused


def test_unplugged_cable_is_a_printer_error():
    class Unplugged(DryRunTransport):
        def write_line(self, line):
            if line.startswith("G1"):
                raise OSError("device disconnected")
            super().write_line(line)
    pr = Printer(RigConfig(), dry_run=True, transport=Unplugged(echo=None), log=quiet)
    pr.connect()
    with pytest.raises(printer.PrinterError, match="disconnected"):
        pr.move_to(200, 100, 180)


def test_camera_failure_keeps_the_report(outdir):
    class Broken(camera.FakeCamera):
        def capture(self):
            if self.captures == 0:
                self.captures += 1
                raise RuntimeError("no frame")
            return super().capture()
    pr, _ = dry_printer()
    report = bridge.run_experiment({"moves": [{"x": 200, "y": 100, "z": 180, "photo": True}]}, pr, Broken(),
                                   outdir, log=quiet)
    assert report["photos"] == [] and "camera failed" in report["events"][0]["event"]
    assert report["crashed_in_move"] is None and (outdir / report["end_photo"]).is_file()


def test_move_refused_below_floor_sends_nothing():
    pr, t = dry_printer()
    n = len(t.sent)
    with pytest.raises(LimitError):
        pr.move_to(100, 100, 50)
    assert len(t.sent) == n


def test_error_reply_raises():
    class Grumpy(DryRunTransport):
        def write_line(self, line):
            super().write_line(line)
            if line.startswith("G1"):
                self._out = ["Error:Line Number is not Last Line Number+1"]
    cfg = RigConfig()
    pr = Printer(cfg, dry_run=True, transport=Grumpy(echo=None), log=quiet)
    pr.connect()
    with pytest.raises(printer.PrinterError):
        pr.move_to(200, 100, 180)


def test_emergency_stop_blocks_further_motion():
    pr, t = dry_printer()
    pr.emergency_stop()
    assert t.sent[-1] == "M112"
    with pytest.raises(printer.PrinterError):
        pr.move_to(200, 100, 180)


# ---------------------------------------------------------------------------------------------------------------
# The bridge: a dry run in the simulation's format
# ---------------------------------------------------------------------------------------------------------------

def sample_request():
    return {"moves": [
        {"x": 120, "y": 100, "z": 180, "photo": True},
        {"x": 60, "y": 160, "z": 170, "photo": True},
        {"x": 60, "y": 160, "z": 120},
        {"x": 190, "y": 60, "z": 140, "photo": False},
        {"x": 240, "y": 105, "z": 180, "photo": True},
    ]}


def test_dry_run_report_matches_simulation_schema(outdir):
    jsonschema = pytest.importorskip("jsonschema")
    req_schema, rep_schema = schemas()
    req = sample_request()
    jsonschema.validate(req, req_schema)
    pr, t = dry_printer(RigConfig(z_floor_mm=100))
    cam = camera.FakeCamera()
    report = bridge.run_experiment(req, pr, cam, outdir, rationale="test", log=quiet)
    jsonschema.validate(report, rep_schema)
    assert report["crashed_in_move"] is None
    assert report["events"] == []
    assert report["final_position"] == [240.0, 105.0, 180.0]
    assert [p["move"] for p in report["photos"]] == [1, 2, 5]
    assert report["photos"][1]["nozzle"] == [60.0, 160.0, 170.0]
    assert report["photos"][0]["image"] == "lab/experiments/0001/photo_move01.png"
    assert report["end_photo"] == "lab/experiments/0001/photo_end.png"
    for rel in [p["image"] for p in report["photos"]] + [report["end_photo"]]:
        im = Image.open(outdir / rel)
        assert im.size == (960, 540) and im.mode == "RGB"
    d = outdir / "lab" / "experiments" / "0001"
    assert json.loads((d / "request.json").read_text()) == req
    assert json.loads((d / "report.json").read_text()) == report
    hw = json.loads((d / "hardware.json").read_text())
    assert hw["sensing"].startswith("none") and hw["gcode"]
    line = json.loads((outdir / "lab" / "experiments.jsonl").read_text().splitlines()[0])
    assert line["experiment"] == 1 and line["rationale"] == "test" and line["report"] == report
    # every sideways G1 is at or above the travel height; no G1 under the floor
    prev = (240.0, 105.0, 180.0)
    for g in g1_lines(t):
        cur = (g["X"], g["Y"], g["Z"])
        if math.hypot(cur[0] - prev[0], cur[1] - prev[1]) > 1e-9:
            assert cur[2] >= 180 and prev[2] >= 180
        assert cur[2] >= 100
        assert g["F"] <= 3000
        prev = cur
    # the second experiment gets the next folder
    report2 = bridge.run_experiment({"moves": [{"x": 200, "y": 100, "z": 180}]}, pr, cam, outdir, log=quiet)
    assert report2["end_photo"] == "lab/experiments/0002/photo_end.png" and report2["photos"] == []


def test_photo_cap_is_twelve(outdir):
    pr, _ = dry_printer()
    req = {"moves": [{"x": 100 + i, "y": 100, "z": 180, "photo": True} for i in range(15)]}
    report = bridge.run_experiment(req, pr, camera.FakeCamera(), outdir, log=quiet)
    assert len(report["photos"]) == 12 and report["photos"][-1]["move"] == 12


@pytest.mark.parametrize("req, why", [
    ({"moves": [{"x": 100, "y": 100, "z": 50}]}, "floor"),
    ({"moves": [{"x": 300, "y": 100, "z": 150}]}, "X"),
    ({"moves": [{"x": 100, "y": 100, "z": 150, "speed": 5}]}, "must have"),
    ({"moves": [{"x": 100, "y": 100, "z": 150, "photo": "yes"}]}, "photo"),
    ({"moves": []}, "1 to 40"),
    ({"moves": [{"x": 100, "y": 100, "z": 150}] * 41}, "1 to 40"),
    ({"moves": [{"x": 100, "y": 100, "z": 150}], "extra": 1}, "exactly one key"),
])
def test_requests_refused_before_anything_moves(outdir, req, why):
    pr, t = dry_printer()
    n = len(t.sent)
    with pytest.raises(bridge.RequestRefused, match=why):
        bridge.run_experiment(req, pr, camera.FakeCamera(), outdir, log=quiet)
    assert len(t.sent) == n
    assert not (outdir / "lab").exists()


def test_touch_switch_stops_the_run(outdir):
    jsonschema = pytest.importorskip("jsonschema")
    cfg = RigConfig(z_floor_mm=40, travel_z_mm=150, touch_endstop="x_max", touch_step_mm=0.5)
    pr, t = dry_printer(cfg, touch_at_z=72.3, touch_endstop="x_max")
    req = {"moves": [{"x": 100, "y": 100, "z": 150, "photo": True},
                     {"x": 100, "y": 100, "z": 60, "photo": True},
                     {"x": 100, "y": 100, "z": 150}]}
    report = bridge.run_experiment(req, pr, camera.FakeCamera(), outdir, log=quiet)
    jsonschema.validate(report, schemas()[1])
    assert report["crashed_in_move"] == 2
    assert report["events"] == [{"move": 2, "event": bridge.TOUCH_EVENT, "nozzle_z": 72.0}]
    assert [p["move"] for p in report["photos"]] == [1]          # no photo for the move that stopped
    assert report["final_position"][2] == 72.0
    assert "M119" in t.sent
    assert not any(g["Z"] < 72.0 for g in g1_lines(t))


def test_printer_error_gives_a_report(outdir):
    class DiesOnThirdMove(DryRunTransport):
        moves = 0

        def write_line(self, line):
            super().write_line(line)
            if line.startswith("G1"):
                self.moves += 1
                if self.moves == 3:
                    self._out = ["Error:Printer halted. kill() called!"]
    cfg = RigConfig()
    pr = Printer(cfg, dry_run=True, transport=DiesOnThirdMove(echo=None), log=quiet)
    pr.connect()
    req = {"moves": [{"x": 200, "y": 100, "z": 180}, {"x": 150, "y": 100, "z": 180}, {"x": 100, "y": 100, "z": 180}]}
    report = bridge.run_experiment(req, pr, camera.FakeCamera(), outdir, log=quiet)
    assert report["crashed_in_move"] == 3 and pr.needs_reset
    assert "printer stopped answering" in report["events"][0]["event"]
    assert (outdir / report["end_photo"]).is_file()


def test_cli_dry_run(outdir, capsys):
    req = outdir / "req.json"
    req.write_text(json.dumps(sample_request()))
    assert bridge.main(["--dry-run", str(req), "--root", str(outdir / "run")]) == 0
    out = capsys.readouterr().out
    assert "G1 X120.000 Y100.000 Z180.000" in out and "M400" in out
    assert (outdir / "run" / "lab" / "experiments" / "0001" / "report.json").is_file()


def test_cli_refuses_low_z(outdir, capsys):
    req = outdir / "req.json"
    req.write_text(json.dumps({"moves": [{"x": 100, "y": 100, "z": 20}]}))
    assert bridge.main(["--dry-run", str(req), "--root", str(outdir / "run")]) == 2
    assert "refused" in capsys.readouterr().out
    assert not (outdir / "run").exists()


def test_http_server(outdir):
    pr, _ = dry_printer()
    cam = camera.FakeCamera()
    b = bridge.Bridge(pr, cam, outdir, (960, 540))
    server = bridge.LocalServer(("127.0.0.1", 0), bridge.make_handler(b), b)
    port = server.server_address[1]
    stop = threading.Event()

    def loop():
        server.timeout = 0.2
        while not stop.is_set():
            server.handle_request()
    th = threading.Thread(target=loop, daemon=True)
    th.start()
    base = f"http://127.0.0.1:{port}"
    try:
        desc = json.loads(urllib.request.urlopen(base + "/describe").read())
        assert desc["start_mm"] == [240.0, 105.0, 180.0] and desc["ncam_image_px"] == [960, 540]
        assert desc["sensing"].startswith("none")
        body = json.dumps({"request": sample_request(), "rationale": "look"}).encode()
        rep = json.loads(urllib.request.urlopen(urllib.request.Request(
            base + "/experiment", data=body, headers={"Content-Type": "application/json"})).read())
        assert rep["crashed_in_move"] is None and len(rep["photos"]) == 3
        png = urllib.request.urlopen(base + "/files/" + rep["end_photo"]).read()
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(base + "/files/../../printer.py")
        assert e.value.code == 404
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(urllib.request.Request(
                base + "/experiment", data=json.dumps({"moves": [{"x": 1, "y": 1, "z": 5}]}).encode()))
        assert e.value.code == 400
        st = json.loads(urllib.request.urlopen(base + "/status").read())
        assert st["experiments_this_session"] == 1
    finally:
        stop.set()
        th.join(timeout=5)
        server.server_close()


def test_server_binds_localhost_only():
    src = (HW / "bridge.py").read_text()
    assert 'LocalServer(("127.0.0.1", args.http_port)' in src
    assert "0.0.0.0" not in src


# ---------------------------------------------------------------------------------------------------------------
# Camera (no real camera is opened)
# ---------------------------------------------------------------------------------------------------------------

def test_fake_camera_photo():
    cam = camera.FakeCamera(photo_size=(800, 600))
    cam.set_nozzle(120, 100, 150)
    ph = cam.capture()
    im = Image.open(io.BytesIO(ph.png))
    assert im.size == (800, 600) and ph.png[:4] == b"\x89PNG"


class FakeCapture:
    """Stands in for cv2.VideoCapture: frames go from blurry to sharp, then stay sharp."""

    def __init__(self):
        self.grabs = 0
        self.reads = 0
        rng = np.random.default_rng(0)
        self.sharp = (rng.random((120, 160, 3)) * 255).astype(np.uint8)

    def grab(self):
        self.grabs += 1
        return True

    def read(self):
        self.reads += 1
        blur = max(0, 6 - self.reads)
        img = self.sharp.astype(np.float32)
        for _ in range(blur):
            img = (img + np.roll(img, 1, 0) + np.roll(img, 1, 1)) / 3
        return True, img.astype(np.uint8)[:, :, ::-1].copy()

    def release(self):
        pass


def test_uvc_capture_flushes_buffer_and_waits_for_focus():
    cam = camera.UVCCamera(index=99, photo_size=(80, 60), flush_frames=5)
    cam.cap = FakeCapture()            # injected: nothing is opened
    ph = cam.capture()
    assert cam.cap.grabs == 5
    assert cam.cap.reads >= 7          # read until sharpness stopped changing
    assert ph.meta["focus_settled"] is True
    assert Image.open(io.BytesIO(ph.png)).size == (80, 60)


def test_sharpness_orders_blur():
    rng = np.random.default_rng(1)
    a = rng.random((50, 50)) * 255
    b = (a + np.roll(a, 1, 0) + np.roll(a, 1, 1)) / 3
    assert camera.sharpness(a) > camera.sharpness(b)


# ---------------------------------------------------------------------------------------------------------------
# Calibration helpers on synthetic photos
# ---------------------------------------------------------------------------------------------------------------

def test_grid_lines_and_red_marker():
    cam = camera.FakeCamera(photo_size=None, turn_deg=3.0)
    cam.set_nozzle(130, 90, 120)
    rgb = cam.render()
    found = calibrate.find_grid_lines(rgb)
    fams = found["families"]
    expected = []
    for gx in cam.grid_x:
        u = cam.project(gx, 90, 0)[0]
        if 0 <= u < cam.w:
            expected.append(gx)
    n_lines = len(fams[0]) + len(fams[1])
    assert n_lines >= 4, found
    assert len(found["crossings"]) >= 4
    # one family is near the camera turn (3 degrees from the image axes)
    angles = [ln["theta_deg"] for f in fams for ln in f]
    assert any(abs(((a - 3) + 45) % 90 - 45) < 1.5 for a in angles)
    # crossings land on true grid crossings
    true = [cam.project(gx, gy, 0) for gx in cam.grid_x for gy in cam.grid_y]
    true = [p for p in true if p and 0 <= p[0] < cam.w and 0 <= p[1] < cam.h]
    for u, v in found["crossings"]:
        assert min(math.hypot(u - a, v - b) for a, b in true) < 4
    tip = cam.project(130, 90, 120 - cam.pin)
    m = calibrate.find_red_marker(rgb)
    assert m is not None and math.hypot(m["u"] - tip[0], m["v"] - tip[1]) < 3


def test_scale_from_two_photos():
    cam = camera.FakeCamera(photo_size=None, turn_deg=2.0, pin_mm=1.0)   # pin tiny: it moves with the camera
    cam.set_nozzle(120, 100, 120)
    a = cam.render()
    cam.set_nozzle(130, 100, 120)
    b = cam.render()
    r = calibrate.estimate_scale(a, b, 10, 0)
    true_px_per_mm = cam.f / (120 + cam.lens)
    assert abs(r["px_per_mm"] - true_px_per_mm) / true_px_per_mm < 0.03, r
    assert abs(r["turn_deg"] - 2.0) < 1.0, r
