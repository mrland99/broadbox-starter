"""Colony Picker Mission Control: a local web app that follows a colony-picker run live.

    python3 mission-control/app.py --demo                 # replay the recorded demo run, no robot or AI needed
    python3 mission-control/app.py --lab ~/broadbox-trials/<run id>/lab
    python3 mission-control/app.py --latest               # the newest run under ~/broadbox-trials
    python3 mission-control/app.py --demo --export-gif    # write the run as a GIF to mission-control/exports and stop

Then open http://127.0.0.1:8780 . Needs Python 3.10+, numpy and pillow (with uv from the repository root:
`uv run --with pillow python mission-control/app.py --demo`). Binds to 127.0.0.1 only.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import socket
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import protocol  # noqa: E402
import render_gif  # noqa: E402
import runstate  # noqa: E402
import turbidity  # noqa: E402
from notify import Notifier  # noqa: E402

STATIC = HERE / "static"
EXPORTS = HERE / "exports"
MEDIA = HERE.parent / "demo" / "media"
DEMO_LAB = HERE / "demo_run" / "lab"
SPOKEN_TUBE = {"T1": "Tube one", "T2": "Tube two"}

LOG: list = []


def log(text: str):
    line = f"{datetime.now().strftime('%H:%M:%S')}  {text}"
    LOG.append(line)
    del LOG[:-60]
    print(line, flush=True)


class Run:
    """The run being shown: watches the lab folder and reveals each experiment move by move, announcing steps."""

    def __init__(self, lab: Path, demo: bool, budget: int, cam: dict, notifier: Notifier, pace: float,
                 replay: bool, loop: bool, voice_level: str, slack_in_demo: bool):
        self.lab, self.demo, self.budget, self.cam, self.n = lab, demo, budget, cam, notifier
        self.start = protocol.read_start(lab)
        self.pace, self.replay, self.loop = pace, replay or demo, loop
        self.voice_level, self.slack_in_demo = voice_level, slack_in_demo
        self.exps: list = []
        self.cur, self.revealed = -1, 0
        self.notes: list = []
        self.reached: set = set()
        self.morning: dict = {}
        self.version = 0
        self.lock = threading.RLock()
        self._poll_lock = threading.Lock()
        self._restart = threading.Event()
        self.paused = False

    # -- loading ------------------------------------------------------------------------------------------------
    def poll(self):
        with self._poll_lock:                     # one scan at a time, so no experiment is added twice
            new = protocol.scan(self.lab, self.start, {e.number for e in self.exps})
            if not new:
                return
            with self.lock:
                self.exps = sorted(self.exps + new, key=lambda e: e.number)
                self.version += 1
            for e in new:
                log(f"Experiment {e.number} found: {e.executed} moves, {len(e.photos)} photos, "
                    f"{len(e.steps)} protocol steps.")

    def watch(self):
        while True:
            try:
                self.poll()
            except Exception as exc:  # noqa: BLE001  a half-written folder must not stop the watcher
                log(f"Watcher: {type(exc).__name__}: {exc}")
            time.sleep(1.0)

    # -- announcing ---------------------------------------------------------------------------------------------
    def announce(self, kind: str, text: str, key: bool, desktop: bool = False, slack: bool = True):
        speak = key or self.voice_level == "all"
        with self.lock:
            self.notes.append({"id": len(self.notes) + 1, "t": datetime.now().strftime("%H:%M:%S"), "kind": kind,
                               "text": text, "speak": speak})
            del self.notes[:-80]
            self.version += 1
        log(f"[{kind}] {text}")
        if speak:
            self.n.speak(text)
        if key and slack and (not self.demo or self.slack_in_demo):
            self.n.slack(("[demo] " if self.demo else "") + text)
        if desktop:
            self.n.desktop_alert("Colony picker", text)

    def _sleep(self, seconds: float):
        end = time.time() + seconds
        while time.time() < end:
            if self._restart.is_set():
                return
            time.sleep(0.05)
            if self.paused:
                end += 0.05

    # -- the director -------------------------------------------------------------------------------------------
    def direct(self):
        if not self.replay:
            with self.lock:
                if self.exps:
                    self.cur, self.revealed = len(self.exps) - 1, self.exps[-1].executed
                    for e in self.exps:
                        self.reached |= {s["id"] for s in e.steps}
                    log(f"Caught up with {len(self.exps)} experiments already in the folder (no voice for those).")
        while True:
            if self._restart.is_set():
                self._restart.clear()
                with self.lock:
                    self.cur, self.revealed, self.notes, self.reached = -1, 0, [], set()
                    self.version += 1
                log("Replay restarted.")
            with self.lock:
                nxt = self.cur + 1 if self.cur + 1 < len(self.exps) else None
            if nxt is None:
                if self.demo and self.loop and self.cur >= 0:
                    self._sleep(20)
                    if not self._restart.is_set():
                        self._restart.set()
                    continue
                time.sleep(0.3)
                continue
            self.play(nxt)

    def play(self, i: int):
        e = self.exps[i]
        with self.lock:
            self.cur, self.revealed = i, 0
            self.version += 1
        self.announce("experiment", f"Experiment {e.number}: {e.rationale or 'started.'}", key=False)
        self._sleep(self.pace * 3)
        for k in range(1, e.executed + 1):
            if self._restart.is_set():
                return
            with self.lock:
                self.revealed = k
                self.version += 1
            said = False
            for s in e.steps:
                if s["move"] == k and s["id"] != "park":
                    first = s["id"] not in self.reached
                    self.reached.add(s["id"])
                    self.announce("step", s["sentence"], key=first)
                    said = said or first or self.voice_level == "all"
            if e.crashed_in_move == k:
                self.announce("crash", protocol.crash_sentence(e), key=True, desktop=True)
                said = True
            self._sleep(self.pace * (5 if said else 1))
        park = next((s for s in e.steps if s["id"] == "park"), None)
        if park:
            first = "park" not in self.reached
            self.reached.add("park")
            self.announce("complete", park["sentence"], key=True, desktop=first, slack=False)
            if first:
                moves = sum(1 for a, b in zip(e.path, e.path[1:]) if a != b)
                self.n.slack(("[demo] " if self.demo else "") +
                             f"Protocol complete in experiment {e.number}: both colonies picked into their tubes, "
                             f"pin washed twice, back at the start. {e.distance:.0f} mm travelled in {moves} moves.")
        used = e.number
        left = self.budget - used
        if used == self.budget:
            self.announce("budget", f"All {self.budget} experiments are used.", key=True, desktop=True)
        elif left in (5, 2):
            self.announce("budget", f"{used} of {self.budget} experiments used. {left} left.", key=True)
        self._sleep(self.pace * 6)

    def restart(self):
        self.n.stop_speaking()
        self._restart.set()

    # -- what the page shows ------------------------------------------------------------------------------------
    def url(self, path) -> str:
        try:
            rel = Path(path).resolve().relative_to(self.lab.resolve())
            return "/file/" + quote(str(rel))
        except ValueError:
            return ""

    def state(self) -> dict:
        with self.lock:
            exps, cur, rev = list(self.exps), self.cur, self.revealed
            notes, version = list(self.notes[-40:]), self.version
        if cur < 0:
            snap = runstate.snapshot([], -1, 0, self.budget, self.start, self.cam)
        else:
            snap = runstate.snapshot(exps, cur, rev, self.budget, self.start, self.cam, url=self.url)
        _strip_files(snap)
        return {**snap, "version": version, "mode": "demo" if self.demo else "live",
                "lab": str(self.lab).replace(str(Path.home()), "~"), "found": len(exps), "notes": notes,
                "log": LOG[-14:], "notify": {**self.n.status(), "voice_level": self.voice_level,
                                              "laptop_voice_on": self.n.speak_on_laptop},
                "pace": self.pace, "paused": self.paused, "morning": self.morning, "exports": list_exports()}


def _strip_files(obj):
    if isinstance(obj, dict):
        obj.pop("file", None)
        for v in obj.values():
            _strip_files(v)
    elif isinstance(obj, list):
        for v in obj:
            _strip_files(v)


def list_exports():
    if not EXPORTS.is_dir():
        return []
    files = sorted(EXPORTS.glob("*.gif"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
    return [{"name": f.name, "url": "/exports/" + quote(f.name), "mb": round(f.stat().st_size / 1e6, 1)} for f in files]


def samples():
    return sorted(p.name for p in MEDIA.glob("tube*_before_incubation_*.jpg")) if MEDIA.is_dir() else []


def _image_bytes(spec: dict) -> bytes:
    if spec.get("sample"):
        name = Path(spec["sample"]).name
        if name not in samples():
            raise ValueError("unknown sample photo")
        return (MEDIA / name).read_bytes()
    data = spec.get("data") or ""
    if "," in data:
        data = data.split(",", 1)[1]
    raw = base64.b64decode(data)
    if len(raw) > 40_000_000:
        raise ValueError("photo larger than 40 MB")
    return raw


def morning_check(run: Run, body: dict) -> dict:
    tube = body.get("tube") if body.get("tube") in ("T1", "T2") else "T1"
    before = _image_bytes(body["before"])
    bm = turbidity.measure(before, body.get("box_before"))
    simulated = bool(body.get("after", {}).get("simulate"))
    if simulated:
        if not bm.get("ok"):
            raise ValueError("the tube was not found in the before photo, so a cloudy test photo cannot be made")
        after = turbidity.simulate_cloudy(before, bm)
    else:
        after = _image_bytes(body["after"])
    am = turbidity.measure(after, body.get("box_after"), fallback_box=bm.get("tube_box_frac"))
    v = turbidity.verdict(bm, am)
    word = {"yes": "growth, yes", "no": "no growth, still clear", "unclear": "unclear, check by eye",
            "unknown": "could not be checked"}[v["call"]]
    spoken = f"{SPOKEN_TUBE[tube]}: {word}."
    if simulated:
        spoken = f"Test with a simulated cloudy photo. {spoken}"
    result = {"tube": tube, **v, "simulated": simulated, "before": bm, "after": am, "spoken": spoken,
              "at": datetime.now().strftime("%H:%M")}
    run.morning[tube] = {k: result[k] for k in ("tube", "call", "change", "print_change", "sentence", "simulated",
                                                 "spoken", "at")}
    run.announce("growth", spoken + " " + v["sentence"], key=True, desktop=not simulated, slack=not simulated)
    b64 = lambda b: "data:image/jpeg;base64," + base64.b64encode(b).decode()  # noqa: E731
    result["before_image"] = b64(turbidity.annotate(before, bm))
    result["after_image"] = b64(turbidity.annotate(after, am))
    return result


def make_handler(run: Run, notifier: Notifier):
    class Handler(BaseHTTPRequestHandler):
        server_version = "MissionControl/1"

        def log_message(self, *a):
            pass

        def _send(self, code: int, body: bytes, ctype: str, cache: bool = False):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "max-age=3600" if cache else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj).encode("utf-8"), "application/json")

        def _file(self, root: Path, rel: str, cache=True):
            try:
                p = (root / unquote(rel)).resolve()
                p.relative_to(root.resolve())
            except (ValueError, OSError):
                return self._json({"error": "not found"}, 404)
            if not p.is_file():
                return self._json({"error": "not found"}, 404)
            ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            self._send(200, p.read_bytes(), ctype, cache=cache)

        def do_GET(self):
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                return self._file(STATIC, "index.html", cache=False)
            if path.startswith("/static/"):
                return self._file(STATIC, path[len("/static/"):], cache=False)
            if path == "/api/state":
                return self._json(run.state())
            if path == "/api/samples":
                return self._json({"samples": samples()})
            if path.startswith("/sample/"):
                return self._file(MEDIA, path[len("/sample/"):])
            if path.startswith("/file/"):
                return self._file(run.lab, path[len("/file/"):])
            if path.startswith("/exports/"):
                return self._file(EXPORTS, path[len("/exports/"):])
            return self._json({"error": "not found"}, 404)

        def do_POST(self):
            path = urlparse(self.path).path
            n = int(self.headers.get("Content-Length") or 0)
            if n > 120_000_000:
                return self._json({"error": "request too large"}, 413)
            try:
                body = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self._json({"error": "not JSON"}, 400)
            try:
                if path == "/api/control":
                    return self._json(control(run, notifier, body))
                if path == "/api/morning":
                    return self._json(morning_check(run, body))
                if path == "/api/export":
                    with run.lock:
                        exps = list(run.exps)
                    if not exps:
                        return self._json({"error": "No experiments yet, so there is nothing to export."}, 400)
                    t = time.time()
                    out = render_gif.export(exps, run.budget, run.start, run.cam, scale=float(body.get("scale", 1.0)))
                    log(f"GIF written: {out.name}, {out.stat().st_size / 1e6:.1f} MB in {time.time() - t:.0f} s.")
                    return self._json({"name": out.name, "url": "/exports/" + quote(out.name),
                                       "mb": round(out.stat().st_size / 1e6, 1)})
                if path == "/api/slack_gif":
                    f = (EXPORTS / Path(body.get("name", "")).name)
                    if not f.is_file():
                        return self._json({"error": "no such GIF"}, 404)
                    ok = notifier.upload(f.read_bytes(), f.name, "Colony picker run, from mission control.")
                    return self._json({"queued": ok, "reason": None if ok else
                                       "Set SLACK_BOT_TOKEN and SLACK_CHANNEL to upload files to Slack."})
            except Exception as exc:  # noqa: BLE001
                log(f"{path}: {type(exc).__name__}: {exc}")
                return self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)
            return self._json({"error": "not found"}, 404)
    return Handler


def control(run: Run, notifier: Notifier, body: dict) -> dict:
    a = body.get("action")
    if a == "mute":
        notifier.muted = bool(body.get("value", True))
        if notifier.muted:
            notifier.stop_speaking()
    elif a == "laptop_voice":
        notifier.speak_on_laptop = bool(body.get("value"))
    elif a == "voice_level":
        run.voice_level = "all" if body.get("value") == "all" else "key"
    elif a == "pace":
        run.pace = min(3.0, max(0.05, float(body.get("value", 0.45))))
    elif a == "pause":
        run.paused = bool(body.get("value"))
    elif a == "restart":
        run.restart()
    elif a == "say":                                     # a test sentence from the page
        run.announce("test", "Mission control is ready. Voice check.", key=True, slack=False)
    with run.lock:
        run.version += 1
    return {"ok": True}


def free_port(start: int, fixed: bool) -> int:
    for port in ([start] if fixed else range(start, start + 30)):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise SystemExit(f"Port {start} is busy. Choose another with --port.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Colony Picker Mission Control")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--demo", action="store_true", help="replay the recorded demo run (the default with no lab)")
    src.add_argument("--lab", help="a BroadBox lab folder (or the agent's folder that holds lab/)")
    src.add_argument("--latest", action="store_true", help="the newest run under ~/broadbox-trials")
    p.add_argument("--port", type=int, default=None, help="default 8780, or the next free port")
    p.add_argument("--budget", type=int, default=20)
    p.add_argument("--pace", type=float, default=0.45, help="seconds per move when replaying (default 0.45)")
    p.add_argument("--replay", action="store_true", help="live mode: also replay experiments already in the folder")
    p.add_argument("--loop", action="store_true", help="demo mode: start again 20 s after the end")
    p.add_argument("--voice", default=None, help="macOS voice name for say, e.g. Samantha")
    p.add_argument("--voice-level", choices=["key", "all"], default="key",
                   help="key: speak first-time steps, crashes, the finish and the budget; all: every step")
    p.add_argument("--no-desktop", action="store_true", help="no macOS notifications")
    p.add_argument("--quiet", action="store_true", help="start with the laptop voice off (the page can turn it on)")
    p.add_argument("--slack-in-demo", action="store_true", help="also post the demo's messages to Slack")
    p.add_argument("--export-gif", action="store_true", help="write the run as a GIF and stop")
    p.add_argument("--gif-scale", type=float, default=1.0, help="GIF size, 1.0 = 1280 x 720")
    p.add_argument("--check-tubes", nargs=2, metavar=("BEFORE", "AFTER"), help="compare two tube photos and stop")
    for k in ("dx", "dy", "turn_deg", "hfov_deg", "lens_mm"):
        p.add_argument(f"--cam-{k.replace('_', '-')}", type=float, default=None, dest=f"cam_{k}",
                       help="camera mount, for drawing photos on the deck map only")
    a = p.parse_args(argv)

    if a.check_tubes:
        out = turbidity.check_pair(Path(a.check_tubes[0]), Path(a.check_tubes[1]))
        print(out["sentence"])
        print(json.dumps({k: out[k] for k in ("call", "change", "print_change")}))
        return 0

    if a.lab:
        lab, demo = protocol.find_lab(a.lab), False
    elif a.latest:
        lab, demo = protocol.latest_trial_lab(), False
        if lab is None:
            raise SystemExit("No run found under ~/broadbox-trials. Start one with `uv run broadbox serve`.")
    else:
        lab, demo = DEMO_LAB, True
        if not (lab / "experiments").is_dir():
            raise SystemExit("The demo run is missing. Make it with: "
                             "uv run --with pillow python mission-control/demo_run.py")
    cam = runstate.camera_geometry({k: getattr(a, f"cam_{k}") for k in ("dx", "dy", "turn_deg", "hfov_deg",
                                                                         "lens_mm")})

    if a.export_gif:
        start = protocol.read_start(lab)
        exps = protocol.scan(lab, start, set())
        if not exps:
            raise SystemExit(f"No finished experiments in {lab}.")
        t = time.time()
        out = render_gif.export(exps, a.budget, start, cam, scale=a.gif_scale)
        print(f"Wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {time.time() - t:.0f} s)")
        return 0

    log(f"Mode: {'demo replay' if demo else 'live'}; lab folder {lab}")
    log(f"Camera drawing: {cam['source']}.")
    notifier = Notifier(log, desktop=not a.no_desktop, voice=a.voice)
    if a.quiet:
        notifier.speak_on_laptop = False
    port = free_port(a.port or 8780, fixed=a.port is not None)
    run = Run(lab, demo, a.budget, cam, notifier, a.pace, a.replay, a.loop, a.voice_level, a.slack_in_demo)
    run.poll()
    threading.Thread(target=run.direct, daemon=True).start()
    if not demo:
        threading.Thread(target=run.watch, daemon=True).start()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), make_handler(run, notifier))
    httpd.daemon_threads = True
    log(f"Open http://127.0.0.1:{port}  (Ctrl+C stops it)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("Stopped.")
    finally:
        notifier.stop_speaking()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
