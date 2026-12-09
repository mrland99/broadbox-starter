"""Run one colony-picker experiment on the real Prusa MK3S, in the same format as the simulation's nozzle_camera
version.

A request is {"moves": [{"x", "y", "z", "photo"?}, ...]} (1 to 40 moves, printer mm, z = nozzle height). The
nozzle first goes to the start position (as every simulated experiment starts there), then visits the moves in
order. After each move it waits for the printer to finish (M400); at each move marked "photo" (at most 12) it lets
the carriage settle and takes a photo with the nozzle camera; it always takes one more photo where it ended.

The report has the simulation's fields: events, crashed_in_move, final_position, photos [{move, nozzle, image}] and
end_photo. Image paths are relative to the run folder (--root), e.g. "lab/experiments/0003/photo_move01.png", the
same as the simulation's lab folders, so mission control and the agent read them the same way.

What differs from the simulation (see README.md):
  * Sideways moves rise to the safe travel height first (the simulation moves in straight diagonal lines).
  * Nothing is sensed unless a touch switch is wired (touch_endstop). Then a touch is reported as an event
    "the pin tip touched something (touch switch closed)" and the run stops there, with crashed_in_move set,
    because a switch cannot tell agar from plastic. Liquids and picks are never sensed.
  * Extra facts (every G-code line, the real path, camera settings) go into hardware.json beside report.json,
    because the report schema allows no extra fields.

Commands (run from the nozzle-cam folder):
    python hardware/bridge.py --dry-run hardware/examples/look_around.json
    python hardware/bridge.py --config hardware/rig.json hardware/examples/look_around.json      (LIVE)
    python hardware/bridge.py --serve --dry-run                       (http://127.0.0.1:8765, fake printer)
    python hardware/bridge.py --serve --config hardware/rig.json      (LIVE, localhost only)

HTTP endpoints (--serve, bound to 127.0.0.1 only):
    GET  /describe                    start position, grid lines, limits, photo size, what is sensed
    GET  /status                      busy flag, experiments done, whether the printer needs a reset
    POST /experiment                  body: the request, or {"request": ..., "rationale": "..."}; returns the report
    GET  /files/<path>                a file under the run folder, e.g. /files/lab/experiments/0001/photo_end.png
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import unquote, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from camera import FakeCamera, UVCCamera  # noqa: E402
from printer import (LimitError, Printer, PrinterError, RigConfig, add_rig_args, build_config,  # noqa: E402
                     check_position)

MAX_MOVES = 40
TOUCH_EVENT = "the pin tip touched something (touch switch closed)"


class RequestRefused(ValueError):
    """The request was refused before anything moved (no experiment is used up)."""


# ----------------------------------------------------------------------------------------------------------------
# Request checking
# ----------------------------------------------------------------------------------------------------------------


def validate_request(request, cfg: RigConfig) -> list:
    """Check the request against the simulation's request schema and the rig's safety rules. Returns the moves."""
    if not isinstance(request, dict) or set(request) != {"moves"}:
        raise RequestRefused('the request must be an object with exactly one key, "moves"')
    moves = request["moves"]
    if not isinstance(moves, list) or not 1 <= len(moves) <= MAX_MOVES:
        raise RequestRefused(f"moves must be a list of 1 to {MAX_MOVES} positions")
    for i, m in enumerate(moves, start=1):
        if not isinstance(m, dict):
            raise RequestRefused(f"move {i} is not an object")
        extra = set(m) - {"x", "y", "z", "photo"}
        if extra or not {"x", "y", "z"} <= set(m):
            raise RequestRefused(f"move {i} must have x, y, z and optionally photo (got {sorted(m)})")
        if "photo" in m and not isinstance(m["photo"], bool):
            raise RequestRefused(f"move {i}: photo must be true or false")
        for k in ("x", "y", "z"):
            if isinstance(m[k], bool) or not isinstance(m[k], (int, float)):
                raise RequestRefused(f"move {i}: {k} must be a number")
        if not 0 <= m["z"] <= 200:
            raise RequestRefused(f"move {i}: z {m['z']} is outside 0 to 200 mm")
        try:
            check_position(cfg, float(m["x"]), float(m["y"]), float(m["z"]))
        except LimitError as e:
            raise RequestRefused(f"move {i}: {e}") from None
    return moves


# ----------------------------------------------------------------------------------------------------------------
# One experiment
# ----------------------------------------------------------------------------------------------------------------


def next_experiment_dir(root: Path) -> tuple:
    exp = root / "lab" / "experiments"
    exp.mkdir(parents=True, exist_ok=True)
    nums = [int(p.name) for p in exp.iterdir() if p.is_dir() and p.name.isdigit()]
    n = max(nums, default=0) + 1
    d = exp / f"{n:04d}"
    d.mkdir()
    return n, d


def _r(v: float) -> float:
    return round(float(v), 2)


def run_experiment(request, printer: Printer, camera, root: Path, rationale: str = "",
                   log=print) -> dict:
    """Replay the moves on the printer, take the photos, and write request.json, the PNGs, hardware.json and,
    last, report.json under root/lab/experiments/NNNN/. Returns the report (image paths relative to root)."""
    cfg = printer.cfg
    moves = validate_request(request, cfg)
    root = Path(root)
    n, d = next_experiment_dir(root)
    rel = f"lab/experiments/{n:04d}"
    (d / "request.json").write_text(json.dumps({"moves": moves}) + "\n")
    t_start = time.time()
    g0 = len(printer.gcode_log)
    events, photos, path_log, cam_meta = [], [], [], {}
    crashed: Optional[int] = None
    stop_reason: Optional[str] = None
    interrupted = False

    def snap(name: str):
        if hasattr(camera, "set_nozzle") and printer.pos is not None:
            camera.set_nozzle(*printer.pos)
        time.sleep(cfg.settle_s if not printer.dry_run else 0)
        ph = camera.capture()
        (d / name).write_bytes(ph.png)
        if ph.full_png is not None:
            (d / name.replace(".png", "_full.png")).write_bytes(ph.full_png)
        cam_meta[name] = {**ph.meta, "photo_px": list(ph.size)}
        return f"{rel}/{name}"

    k = 0
    try:
        if cfg.go_to_start_first:
            log(f"[experiment {n}] going to the start position {cfg.start_mm}")
            res = printer.move_to(*cfg.start_mm)
            path_log.append({"move": 0, "target": list(cfg.start_mm), **_path(res)})
            if res["touched_at"] is not None:
                raise PrinterError(f"the touch switch closed on the way to the start position at {res['touched_at']}")
        for k, m in enumerate(moves, start=1):
            target = (float(m["x"]), float(m["y"]), float(m["z"]))
            log(f"[experiment {n}] move {k}/{len(moves)} to {target}{' + photo' if m.get('photo') else ''}")
            res = printer.move_to(*target)
            path_log.append({"move": k, "target": list(target), **_path(res)})
            if res["touched_at"] is not None:
                events.append({"move": k, "event": TOUCH_EVENT, "nozzle_z": _r(res["touched_at"][2])})
                crashed, stop_reason = k, "touch switch closed"
                break
            if m.get("photo") and len(photos) < cfg.max_photos:
                try:
                    image = snap(f"photo_move{k:02d}.png")
                except Exception as e:     # the printer is fine; record the failure and go on
                    cam_meta[f"photo_move{k:02d}.png"] = {"error": str(e)}
                    events.append({"move": k, "event": f"the camera failed to take the photo ({e})",
                                   "nozzle_z": _r(printer.pos[2]) if printer.pos else None})
                    continue
                photos.append({"move": k, "nozzle": [float(m["x"]), float(m["y"]), float(m["z"])],
                               "image": image})
    except KeyboardInterrupt:
        interrupted = True
        crashed, stop_reason = max(k, 1), "stopped by the operator (Ctrl-C); M112 sent"
        events.append({"move": max(k, 1), "event": "the run was stopped by the operator",
                       "nozzle_z": _r(printer.pos[2]) if printer.pos else None})
    except PrinterError as e:
        printer.emergency_stop()
        printer.needs_reset = True
        crashed, stop_reason = max(k, 1), f"printer error: {e}"
        events.append({"move": max(k, 1), "event": f"the printer stopped answering or refused a command ({e})",
                       "nozzle_z": _r(printer.pos[2]) if printer.pos else None})
    # Always an end photo (the camera does not depend on the printer).
    end_photo = None
    try:
        end_photo = snap("photo_end.png")
    except Exception as e:   # a camera failure must not lose the report
        cam_meta["photo_end.png"] = {"error": str(e)}
    pos = printer.pos
    if not interrupted and not getattr(printer, "needs_reset", False):
        try:
            pos = printer.where() or pos
        except Exception:
            pass
    report = {"events": [{key: v for key, v in e.items() if v is not None} for e in events],
              "crashed_in_move": crashed,
              "final_position": [_r(v) for v in pos] if pos else [],
              "photos": photos}
    if end_photo:
        report["end_photo"] = end_photo
    hardware = {"experiment": n, "started": datetime.fromtimestamp(t_start, timezone.utc).isoformat(),
                "seconds": round(time.time() - t_start, 1), "dry_run": printer.dry_run,
                "stop_reason": stop_reason,
                "sensing": (f"touch switch on endstop '{cfg.touch_endstop}' via M119" if cfg.touch_endstop
                            else "none: no contact, liquid or crash is sensed on this rig"),
                "safe_travel": cfg.safe_travel, "travel_z_mm": cfg.travel_z_mm,
                "z_floor_mm": cfg.effective_z_floor(), "feed_xy": cfg.feed_xy, "feed_z": cfg.feed_z,
                "nozzle_travel_mm": round(sum(p["distance_mm"] for p in path_log if p["move"] > 0), 2),
                "path": path_log, "camera": cam_meta, "gcode": printer.gcode_log[g0:]}
    (d / "hardware.json").write_text(json.dumps(hardware, indent=1) + "\n")
    (d / "report.json").write_text(json.dumps(report) + "\n")       # last, as BroadBox writes it
    line = {"experiment": n, "at": datetime.now(timezone.utc).isoformat(), "request": {"moves": moves},
            "rationale": rationale, "cost": 1, "report": report}
    with open(root / "lab" / "experiments.jsonl", "a") as fh:
        fh.write(json.dumps(line) + "\n")
    log(f"[experiment {n}] done: crashed_in_move={crashed}, {len(photos)} photos, report {rel}/report.json")
    if interrupted:
        raise KeyboardInterrupt
    return report


def _path(res: dict) -> dict:
    return {"segments": [[_r(v) for v in p] for p in res["segments"]], "distance_mm": round(res["distance_mm"], 2),
            "touched_at": [_r(v) for v in res["touched_at"]] if res["touched_at"] is not None else None}


def describe(cfg: RigConfig, dry_run: bool, photo_px) -> dict:
    """What the agent is told at the start, as in the simulation's describe tool, plus the rig's rules."""
    return {"rig": "Prusa i3 MK3S colony picker (real hardware)" + (" - DRY RUN, fake printer" if dry_run else ""),
            "start_mm": cfg.start_mm, "grid_x_mm": cfg.grid_x_mm, "grid_y_mm": cfg.grid_y_mm,
            "pin_length_mm": cfg.pin_length_mm, "max_moves": MAX_MOVES, "ncam_max_photos": cfg.max_photos,
            "ncam_image_px": list(photo_px),
            "limits_mm": {"x": [cfg.x_min, cfg.x_max], "y": [cfg.y_min, cfg.y_max],
                          "z": [cfg.effective_z_floor(), cfg.z_max_mm]},
            "travel_z_mm": cfg.travel_z_mm if cfg.safe_travel else None,
            "sensing": ("touch switch: a touch stops the run and is reported with the nozzle Z" if cfg.touch_endstop
                        else "none: contact, picks, liquids and crashes are NOT sensed; use the photos"),
            "notes": ("Sideways moves first rise to travel_z_mm. Any Z below the floor is refused before anything "
                      "moves. Photos are taken after the move has finished and the carriage has settled.")}


# ----------------------------------------------------------------------------------------------------------------
# Localhost HTTP server
# ----------------------------------------------------------------------------------------------------------------


class Bridge:
    def __init__(self, printer: Printer, camera, root: Path, photo_px):
        self.printer, self.camera, self.root, self.photo_px = printer, camera, Path(root), photo_px
        self.busy = False
        self.done = 0


def make_handler(bridge: Bridge):
    class Handler(BaseHTTPRequestHandler):
        def _json(self, code: int, obj) -> None:
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = unquote(urlparse(self.path).path)
            if path == "/describe":
                return self._json(200, describe(bridge.printer.cfg, bridge.printer.dry_run, bridge.photo_px))
            if path == "/status":
                return self._json(200, {"busy": bridge.busy, "experiments_this_session": bridge.done,
                                        "needs_reset": getattr(bridge.printer, "needs_reset", False),
                                        "position": bridge.printer.pos, "dry_run": bridge.printer.dry_run})
            if path.startswith("/files/"):
                target = (bridge.root / path[len("/files/"):]).resolve()
                if bridge.root.resolve() not in target.parents or not target.is_file():
                    return self._json(404, {"error": "not found"})
                data = target.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png" if target.suffix == ".png" else "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return None
            return self._json(404, {"error": "unknown path"})

        def do_POST(self):
            if urlparse(self.path).path != "/experiment":
                return self._json(404, {"error": "unknown path"})
            if getattr(bridge.printer, "needs_reset", False):
                return self._json(503, {"error": "the printer needs a reset after an error; restart the bridge"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
            except (ValueError, json.JSONDecodeError):
                return self._json(400, {"error": "body is not JSON"})
            rationale = ""
            if isinstance(body, dict) and "request" in body:
                rationale = str(body.get("rationale", ""))
                body = body["request"]
            try:
                validate_request(body, bridge.printer.cfg)
            except RequestRefused as e:
                return self._json(400, {"refused": str(e)})
            bridge.busy = True
            try:
                report = run_experiment(body, bridge.printer, bridge.camera, bridge.root, rationale)
            except (RequestRefused, LimitError) as e:
                return self._json(400, {"refused": str(e)})
            except Exception as e:    # never leave the caller hanging; the folder keeps what was written
                return self._json(500, {"error": f"{type(e).__name__}: {e}"})
            finally:
                bridge.busy = False
            bridge.done += 1
            return self._json(200, report)

        def log_message(self, fmt, *args):
            sys.stderr.write("[http] " + (fmt % args) + "\n")

    return Handler


class LocalServer(HTTPServer):
    """Single-threaded (one experiment at a time). While idle it asks the printer for its position every
    keepalive_s seconds, which also keeps the firmware's idle timer from switching the motors off (best effort)."""
    timeout = 30.0

    def __init__(self, addr, handler, bridge: Bridge):
        super().__init__(addr, handler)
        self.bridge = bridge

    def handle_timeout(self):
        pr = self.bridge.printer
        if not pr.dry_run and not getattr(pr, "needs_reset", False):
            try:
                pr.where()
            except Exception as e:
                print(f"keepalive M114 failed: {e}")


# ----------------------------------------------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------------------------------------------


def confirm_live(printer: Printer, yes: bool) -> None:
    cfg = printer.cfg
    print("\nLIVE RUN on the real printer.")
    print(f"  printer reports the nozzle at {printer.pos}")
    print(f"  Z floor {cfg.effective_z_floor()} mm, safe travel height {cfg.travel_z_mm} mm, "
          f"pin length {cfg.pin_length_mm} mm, feed XY {cfg.feed_xy} / Z {cfg.feed_z} mm/min")
    print(f"  touch sensing: {cfg.touch_endstop or 'none'}")
    print("  Before typing yes: the position above must be right (homed WITHOUT the pin, or set by hand with\n"
          "  printer.py --set-position), the deck must be clear above the travel height, and one hand must be\n"
          "  on the power switch.")
    if yes:
        print("  (--yes given: not asking)")
        return
    if input("Type yes to start: ").strip().lower() != "yes":
        raise SystemExit("not started")


def make_camera(cfg: RigConfig, args, dry_run: bool):
    size = tuple(cfg.photo_size)
    if dry_run and not args.real_camera:
        return FakeCamera(capture_size=tuple(cfg.capture_size), photo_size=size,
                          pin_mm=cfg.pin_length_mm or 30.0, grid_x_mm=cfg.grid_x_mm, grid_y_mm=cfg.grid_y_mm,
                          save_full=cfg.save_full_resolution)
    if args.fake_camera:
        return FakeCamera(photo_size=size, pin_mm=cfg.pin_length_mm or 30.0)
    if cfg.camera_index is None:
        raise SystemExit("set camera_index in the rig config (or --camera-index). The laptop's own camera is often "
                         "index 0; check with: python hardware/camera.py --list --probe")
    return UVCCamera(cfg.camera_index, capture_size=tuple(cfg.capture_size), photo_size=size,
                     autofocus=cfg.autofocus, focus=cfg.focus, save_full=cfg.save_full_resolution)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Run colony-picker experiments on the real printer.")
    add_rig_args(p)
    p.add_argument("request", nargs="?", help="request JSON file: {\"moves\": [...]}")
    p.add_argument("--root", help="run folder; lab/experiments/NNNN/ is written inside it "
                                  "(default hardware/runs/dry or hardware/runs/live)")
    p.add_argument("--rationale", default="", help="why this experiment (saved in experiments.jsonl)")
    p.add_argument("--serve", action="store_true", help="serve /experiment on http://127.0.0.1:<http-port>")
    p.add_argument("--http-port", type=int, default=8765)
    p.add_argument("--camera-index", type=int, help="OpenCV index of the nozzle camera")
    p.add_argument("--real-camera", action="store_true", help="with --dry-run: use the real camera anyway")
    p.add_argument("--fake-camera", action="store_true", help="live printer, synthetic photos (motion tests)")
    p.add_argument("--yes", action="store_true", help="skip the typed confirmation before a live run")
    args = p.parse_args(argv)
    if not args.serve and not args.request:
        p.error("give a request file, or --serve")
    cfg = build_config(args)
    if args.camera_index is not None:
        cfg.camera_index = args.camera_index
    root = Path(args.root) if args.root else HERE / "runs" / ("dry" if args.dry_run else "live")
    request = None
    if args.request:
        request = json.loads(Path(args.request).read_text())
        try:
            validate_request(request, cfg)      # refuse before connecting to anything
        except RequestRefused as e:
            print(f"refused (nothing moved): {e}")
            return 2
    camera = make_camera(cfg, args, args.dry_run)
    with Printer(cfg, dry_run=args.dry_run) as printer:
        if not args.dry_run:
            confirm_live(printer, args.yes)
        with camera:
            if args.serve:
                bridge = Bridge(printer, camera, root, cfg.photo_size)
                server = LocalServer(("127.0.0.1", args.http_port), make_handler(bridge), bridge)
                print(f"serving on http://127.0.0.1:{args.http_port}  (run folder {root}); Ctrl-C stops "
                      f"and sends M112")
                try:
                    while True:
                        server.handle_request()
                finally:
                    server.server_close()
            report = run_experiment(request, printer, camera, root, args.rationale)
            print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("stopped (Ctrl-C); M112 was sent if a printer was connected")
        sys.exit(130)
    except (LimitError, PrinterError) as e:
        print(f"stopped: {e}")
        sys.exit(2)
