"""A small, cautious driver for the Prusa i3 MK3S colony picker over USB serial.

It sends G-code one line at a time and waits for the firmware's "ok" before sending the next line, so at most one
command is ever queued ahead of the printer. Moves are absolute, in mm, in the printer's own coordinates (Z is the
nozzle height, the pin tip hangs pin_length_mm lower).

SAFETY RULES (all enforced in code, before anything is sent):
  * The printer is never homed automatically. Homing the MK3S drives the nozzle down to the bed to probe it, and the
    pin hanging below the nozzle would hit the bed first. Homing needs the explicit --home flag and a typed "yes".
  * Soft limits: X 0 to 250, Y 0 to 210, Z up to z_max_mm. Any position outside them is refused.
  * A Z floor: every nozzle Z below z_floor_mm is refused. The default floor is 100 mm, high enough that a 40 mm pin
    stays well above everything on the deck. Lower it only after measuring the deck (see README.md).
    If pin_length_mm is set, Z below pin_length_mm + bed_margin_mm is refused too (the pin tip would reach the bed).
  * Safe travel height: before any sideways (XY) move the nozzle first rises to travel_z_mm, moves across at that
    height and only then goes down to the target Z.
  * Feedrates are capped (max_feed_xy, max_feed_z, in mm/min).
  * Ctrl-C sends M112 (emergency stop) and closes the port. M112 is best effort: a hand on the power switch is the
    real emergency stop.
  * Dry run: with dry_run=True nothing is opened; every line is printed and a fake firmware answers "ok".

TOUCH SENSING: the real rig has no touch sensor unless the team wires one. If the pin (or a switch on it) is wired to
a spare endstop input, set touch_endstop to that input's name as printed by M119 (for example "x_max"). Downward
moves are then made in small steps (touch_step_mm) and M119 is read after each step; the first step that reads
TRIGGERED stops the run and reports the nozzle Z. Without that wiring NOTHING is sensed: no contact with the agar,
no liquid, no crash. The report then carries no events, and the photos are the only feedback.

Command line (run from the nozzle-cam folder):
    python hardware/printer.py --list-ports
    python hardware/printer.py --dry-run --goto 120 100 150
    python hardware/printer.py --port /dev/cu.usbmodem14101 --where
    python hardware/printer.py --port /dev/cu.usbmodem14101 --endstops
    python hardware/printer.py --port /dev/cu.usbmodem14101 --goto 120 100 150
    python hardware/printer.py --port /dev/cu.usbmodem14101 --set-position 120 100 150   (G92, after measuring)
    python hardware/printer.py --port /dev/cu.usbmodem14101 --home      (ONLY with the pin removed)
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import math
import re
import signal
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

# ----------------------------------------------------------------------------------------------------------------
# Settings
# ----------------------------------------------------------------------------------------------------------------


@dataclass
class RigConfig:
    """Everything about the physical rig. Load from a JSON file with RigConfig.load(path); unknown keys are refused."""
    port: Optional[str] = None
    baud: int = 115200
    # Where every experiment starts, as in the simulation ([x, y, nozzle z] in mm).
    start_mm: list = field(default_factory=lambda: [240.0, 105.0, 180.0])
    go_to_start_first: bool = True
    # Soft limits (MK3S bed is 250 x 210 mm; Z travel is 210 mm).
    x_min: float = 0.0
    x_max: float = 250.0
    y_min: float = 0.0
    y_max: float = 210.0
    z_max_mm: float = 200.0
    # The lowest nozzle Z ever allowed. Default 100 mm until the deck has been measured.
    z_floor_mm: float = 100.0
    # Pin length measured by the team (mm). If set, Z below pin_length_mm + bed_margin_mm is always refused.
    pin_length_mm: Optional[float] = None
    bed_margin_mm: float = 1.0
    # Sideways moves happen at or above this nozzle Z.
    travel_z_mm: float = 180.0
    safe_travel: bool = True
    # Feedrates in mm/min (G1 F). Slow by default.
    feed_xy: float = 1200.0
    feed_z: float = 300.0
    max_feed_xy: float = 3000.0
    max_feed_z: float = 600.0
    # Serial timeouts (s).
    connect_timeout_s: float = 20.0
    ok_timeout_s: float = 10.0
    move_timeout_s: float = 180.0
    # Optional touch sensing through M119 (see module docstring).
    touch_endstop: Optional[str] = None
    touch_step_mm: float = 0.5
    # Camera and photos.
    # OpenCV index of the nozzle camera. No default on purpose: on a laptop index 0 is usually the built-in camera.
    camera_index: Optional[int] = None
    capture_size: list = field(default_factory=lambda: [1920, 1080])
    photo_size: list = field(default_factory=lambda: [960, 540])
    max_photos: int = 12
    settle_s: float = 0.7
    autofocus: bool = True
    focus: Optional[float] = None
    save_full_resolution: bool = False
    # Public facts handed to the agent, as in the simulation.
    grid_x_mm: list = field(default_factory=lambda: [0, 50, 100, 150, 200, 250])
    grid_y_mm: list = field(default_factory=lambda: [5, 55, 105, 155, 205])

    @classmethod
    def load(cls, path) -> "RigConfig":
        data = json.loads(Path(path).read_text())
        data = {k: v for k, v in data.items() if not k.startswith("_")}   # "_comment" keys are allowed
        names = {f.name for f in dataclasses.fields(cls)}
        unknown = sorted(set(data) - names)
        if unknown:
            raise ValueError(f"unknown settings in {path}: {unknown}")
        return cls(**data)

    def effective_z_floor(self) -> float:
        floor = float(self.z_floor_mm)
        if self.pin_length_mm is not None:
            floor = max(floor, float(self.pin_length_mm) + float(self.bed_margin_mm))
        return floor

    def check(self) -> None:
        """Refuse settings that make the safety rules meaningless."""
        if self.travel_z_mm < self.effective_z_floor():
            raise ValueError(f"travel_z_mm ({self.travel_z_mm}) is below the Z floor ({self.effective_z_floor()})")
        if self.travel_z_mm > self.z_max_mm:
            raise ValueError("travel_z_mm is above z_max_mm")
        if not (self.x_min <= self.start_mm[0] <= self.x_max and self.y_min <= self.start_mm[1] <= self.y_max
                and self.effective_z_floor() <= self.start_mm[2] <= self.z_max_mm):
            raise ValueError(f"start_mm {self.start_mm} is outside the soft limits or below the Z floor")
        if self.feed_xy <= 0 or self.feed_z <= 0:
            raise ValueError("feedrates must be positive")


class LimitError(ValueError):
    """A position or setting broke a safety rule; nothing was sent."""


# ----------------------------------------------------------------------------------------------------------------
# Pure helpers (no serial): limits, path planning, G-code text
# ----------------------------------------------------------------------------------------------------------------


def check_position(cfg: RigConfig, x: float, y: float, z: float) -> None:
    """Raise LimitError if (x, y, z) breaks a soft limit or the Z floor."""
    for name, val in (("x", x), ("y", y), ("z", z)):
        if not isinstance(val, (int, float)) or isinstance(val, bool) or not math.isfinite(val):
            raise LimitError(f"{name} must be a finite number, got {val!r}")
    if not cfg.x_min <= x <= cfg.x_max:
        raise LimitError(f"X {x} is outside {cfg.x_min} to {cfg.x_max} mm")
    if not cfg.y_min <= y <= cfg.y_max:
        raise LimitError(f"Y {y} is outside {cfg.y_min} to {cfg.y_max} mm")
    if z > cfg.z_max_mm:
        raise LimitError(f"Z {z} is above the Z limit {cfg.z_max_mm} mm")
    floor = cfg.effective_z_floor()
    if z < floor:
        why = (f"pin length {cfg.pin_length_mm} mm + margin {cfg.bed_margin_mm} mm"
               if cfg.pin_length_mm is not None and floor > cfg.z_floor_mm else "z_floor_mm")
        raise LimitError(f"Z {z} is below the Z floor {floor:.2f} mm ({why}); lower the floor only after measuring")


def plan_segments(cfg: RigConfig, start, target) -> list:
    """The straight segments that take the nozzle from start to target under the safe-travel rule.

    Returns a list of (x, y, z) points (the start excluded). With safe_travel on, a move that changes X or Y goes
    up first to the highest of (start Z, target Z, travel_z_mm), across at that height, then down to the target Z.
    A move that only changes Z is a single segment.
    """
    sx, sy, sz = (float(v) for v in start)
    tx, ty, tz = (float(v) for v in target)
    sideways = math.hypot(tx - sx, ty - sy) > 1e-6
    if not sideways or not cfg.safe_travel:
        return [(tx, ty, tz)] if (tx, ty, tz) != (sx, sy, sz) else []
    z_up = max(sz, tz, float(cfg.travel_z_mm))
    pts = []
    if sz < z_up:
        pts.append((sx, sy, z_up))
    pts.append((tx, ty, z_up))
    if tz < z_up:
        pts.append((tx, ty, tz))
    return pts


def feed_for(cfg: RigConfig, a, b) -> float:
    """Feedrate (mm/min) for the segment a -> b: the Z feed for anything that moves Z, capped."""
    moves_z = abs(float(b[2]) - float(a[2])) > 1e-9
    if moves_z:
        return min(float(cfg.feed_z), float(cfg.max_feed_z))
    return min(float(cfg.feed_xy), float(cfg.max_feed_xy))


def g1(x: float, y: float, z: float, feed: float) -> str:
    return f"G1 X{x:.3f} Y{y:.3f} Z{z:.3f} F{feed:.0f}"


_POS = re.compile(r"X:\s*(-?\d+\.?\d*)\s+Y:\s*(-?\d+\.?\d*)\s+Z:\s*(-?\d+\.?\d*)")
_ENDSTOP = re.compile(r"^\s*([A-Za-z_]+\w*)\s*:\s*(TRIGGERED|open|H|L)\s*$", re.IGNORECASE)


def parse_m114(lines) -> Optional[tuple]:
    """Read X, Y, Z from an M114 reply such as 'X:10.00 Y:20.00 Z:30.00 E:0.00 Count X: ...'."""
    for line in lines:
        m = _POS.search(line)
        if m:
            return tuple(float(v) for v in m.groups())
    return None


def parse_m119(lines) -> dict:
    """Endstop states from an M119 reply: {'x_min': False, 'z_min': True, ...} (True means TRIGGERED)."""
    out = {}
    for line in lines:
        m = _ENDSTOP.match(line)
        if m:
            out[m.group(1).lower()] = m.group(2).upper() in ("TRIGGERED", "H")
    return out


# ----------------------------------------------------------------------------------------------------------------
# Transports: the real serial port, and a dry-run fake firmware
# ----------------------------------------------------------------------------------------------------------------


class SerialTransport:
    """pyserial wrapper: write a line, read lines."""

    def __init__(self, port: str, baud: int):
        import serial  # pyserial, imported only for live runs
        self.ser = serial.Serial(port, baud, timeout=0.2, write_timeout=2.0)

    def write_line(self, line: str) -> None:
        self.ser.write((line + "\n").encode("ascii"))
        self.ser.flush()

    def read_line(self) -> Optional[str]:
        raw = self.ser.readline()
        if not raw:
            return None
        return raw.decode("ascii", errors="replace").strip()

    def close(self) -> None:
        try:
            self.ser.close()
        except Exception:
            pass


class DryRunTransport:
    """A fake firmware for dry runs and tests. It prints (or records) every line and answers like a Prusa would:
    'start' on connect, 'ok' for everything, a position for M114 and endstop states for M119."""

    def __init__(self, start=(240.0, 105.0, 180.0), echo: Callable[[str], None] = print,
                 touch_at_z: Optional[float] = None, touch_endstop: str = "x_max"):
        self.pos = [float(v) for v in start]
        self.abs = True
        self.sent: list = []
        self.echo = echo
        self.touch_at_z = touch_at_z          # tests: the endstop reads TRIGGERED once nozzle Z <= this
        self.touch_endstop = touch_endstop
        self._out = ["start", "echo: dry run (no printer connected)"]

    def write_line(self, line: str) -> None:
        self.sent.append(line)
        if self.echo:
            self.echo(f"  >> {line}")
        words = line.split(";")[0].split()
        cmd = words[0].upper() if words else ""
        if cmd == "G90":
            self.abs = True
        elif cmd == "G91":
            self.abs = False
        elif cmd in ("G0", "G1", "G92"):
            for w in words[1:]:
                axis = "XYZ".find(w[0].upper())
                if axis >= 0:
                    v = float(w[1:])
                    self.pos[axis] = v if (self.abs or cmd == "G92") else self.pos[axis] + v
        if cmd == "M114":
            self._out.append(f"X:{self.pos[0]:.2f} Y:{self.pos[1]:.2f} Z:{self.pos[2]:.2f} E:0.00 Count X: 0 Y:0 Z:0")
        if cmd == "M119":
            hit = self.touch_at_z is not None and self.pos[2] <= self.touch_at_z + 1e-9
            self._out += ["Reporting endstop status", "x_min: open", "y_min: open", "z_min: open",
                          f"{self.touch_endstop}: {'TRIGGERED' if hit else 'open'}"]
        if cmd == "M112":
            return
        self._out.append("ok")

    def read_line(self) -> Optional[str]:
        return self._out.pop(0) if self._out else None

    def close(self) -> None:
        pass


# ----------------------------------------------------------------------------------------------------------------
# The printer
# ----------------------------------------------------------------------------------------------------------------


class PrinterError(RuntimeError):
    pass


class Printer:
    """Line-by-line G-code with safety rules. Use as a context manager so the port is always closed."""

    def __init__(self, cfg: RigConfig, dry_run: bool = False, transport=None, log: Callable[[str], None] = print):
        cfg.check()
        self.cfg = cfg
        self.dry_run = dry_run
        self.log = log
        self.transport = transport
        self.gcode_log: list = []          # every line sent, with a time stamp
        self.pos: Optional[tuple] = None   # last known nozzle position
        self.needs_reset = False           # set after a printer error or M112; no more moves until restarted
        self._old_sigint = None

    # -- connection -------------------------------------------------------------------------------------------
    def connect(self) -> None:
        if self.transport is None:
            if self.dry_run:
                self.transport = DryRunTransport(start=self.cfg.start_mm, echo=self.log)
            else:
                if not self.cfg.port:
                    raise PrinterError("no serial port given (--port or \"port\" in the rig config)")
                self.transport = SerialTransport(self.cfg.port, self.cfg.baud)
        # The MK3S resets when the port opens and prints "start" after its boot messages.
        deadline = time.monotonic() + (1.0 if self.dry_run else self.cfg.connect_timeout_s)
        seen_start, last_line = False, time.monotonic()
        while time.monotonic() < deadline:
            line = self.transport.read_line()
            if line is None:
                if seen_start and (self.dry_run or time.monotonic() - last_line > 1.5):
                    break                              # boot chatter over
                continue
            last_line = time.monotonic()
            if line.startswith("start"):
                seen_start = True
                deadline = time.monotonic() + 15.0     # boot messages (SD card, settings) follow "start"
        if not seen_start:
            self.log("note: no 'start' from the printer (it may not have reset); checking it answers 'ok'")
        self.send("M110 N0")                          # reset line numbers; proves the firmware answers "ok"
        self.send("G90")                              # absolute positioning for X, Y, Z
        self.send("M83")                              # extruder relative (never used; keeps E harmless)
        self.pos = self.where()
        self.log(f"connected; printer reports nozzle at {self.pos}")

    def close(self) -> None:
        if self.transport is not None:
            self.transport.close()
            self.transport = None

    def __enter__(self):
        try:   # only possible in the main thread; elsewhere Ctrl-C still reaches the main thread's handler
            self._old_sigint = signal.getsignal(signal.SIGINT)
            signal.signal(signal.SIGINT, self._on_ctrl_c)
        except ValueError:
            self._old_sigint = None
        try:
            self.connect()
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *exc):
        self.close()
        if self._old_sigint is not None:
            try:
                signal.signal(signal.SIGINT, self._old_sigint)
            except ValueError:
                pass
        return False

    def _on_ctrl_c(self, signum, frame):
        self.emergency_stop()
        raise KeyboardInterrupt

    def emergency_stop(self) -> None:
        """M112, best effort. The printer then needs a reset (power switch or the knob) before it moves again."""
        self.log("EMERGENCY STOP: sending M112. Switch the printer off if anything is still moving.")
        self.needs_reset = True
        try:
            if self.transport is not None:
                self.transport.write_line("M112")
                self.gcode_log.append({"t": time.time(), "line": "M112"})
        except Exception as e:   # the port may already be gone
            self.log(f"M112 could not be sent: {e}")

    # -- raw lines --------------------------------------------------------------------------------------------
    def send(self, line: str, timeout: Optional[float] = None) -> list:
        """Send one line and wait for 'ok'. Returns the lines the firmware printed before the 'ok'.
        'busy' messages extend the wait (the MK3S prints them during long moves)."""
        if self.transport is None:
            raise PrinterError("not connected")
        timeout = self.cfg.ok_timeout_s if timeout is None else timeout
        self.gcode_log.append({"t": time.time(), "line": line})
        try:
            self.transport.write_line(line)
        except Exception as e:      # e.g. serial.SerialException when the USB cable comes out
            raise PrinterError(f"could not send '{line}': {e}") from e
        reply: list = []
        deadline = time.monotonic() + timeout
        while True:
            if time.monotonic() > deadline:
                raise PrinterError(f"no 'ok' within {timeout:.0f} s after: {line}")
            try:
                got = self.transport.read_line()
            except Exception as e:
                raise PrinterError(f"lost the printer while waiting after '{line}': {e}") from e
            if got is None:
                continue
            low = got.lower()
            if low.startswith("ok"):
                return reply
            if "busy" in low:
                deadline = time.monotonic() + timeout
                continue
            if low.startswith("error") or low.startswith("!!") or "resend" in low or "kill" in low:
                raise PrinterError(f"printer answered '{got}' to: {line}")
            reply.append(got)

    # -- queries ----------------------------------------------------------------------------------------------
    def where(self) -> Optional[tuple]:
        pos = parse_m114(self.send("M114"))
        if pos is not None:
            self.pos = pos
        return pos

    def endstops(self) -> dict:
        return parse_m119(self.send("M119"))

    def wait(self) -> None:
        """M400: return only when every queued move has finished."""
        self.send("M400", timeout=self.cfg.move_timeout_s)

    def touched(self) -> bool:
        if not self.cfg.touch_endstop:
            return False
        return bool(self.endstops().get(self.cfg.touch_endstop.lower(), False))

    # -- motion -----------------------------------------------------------------------------------------------
    def _current(self) -> tuple:
        if self.pos is None:
            self.where()
        if self.pos is None:
            raise PrinterError("the printer did not report its position (M114)")
        return self.pos

    def move_to(self, x: float, y: float, z: float, on_touch: Optional[Callable[[tuple], None]] = None) -> dict:
        """Go to (x, y, z) under every safety rule and wait until the move is finished (M400).

        Returns {"reached": bool, "touched_at": (x, y, z) or None, "segments": [...], "distance_mm": float}.
        With touch sensing on, downward Z segments are made in touch_step_mm steps with an M119 check after each;
        the first TRIGGERED reading stops the move there.
        """
        if self.needs_reset:
            raise PrinterError("the printer was emergency-stopped or failed; reset it and restart before moving")
        check_position(self.cfg, x, y, z)
        start = self._current()
        # The start of a move may be outside the floor (e.g. right after a manual jog); the target never is.
        segs = plan_segments(self.cfg, start, (x, y, z))
        for p in segs:
            if abs(p[0] - start[0]) < 1e-9 and abs(p[1] - start[1]) < 1e-9 and p[2] >= start[2]:
                # A straight rise where the nozzle already is (e.g. leaving the home position at Y -4).
                if p[2] > self.cfg.z_max_mm:
                    raise LimitError(f"Z {p[2]} is above the Z limit {self.cfg.z_max_mm} mm")
                continue
            check_position(self.cfg, *p)
        here, dist = tuple(start), 0.0
        sensing = bool(self.cfg.touch_endstop)
        for p in segs:
            going_down = p[2] < here[2] - 1e-9
            if sensing and going_down:
                steps = max(1, math.ceil((here[2] - p[2]) / float(self.cfg.touch_step_mm)))
                for k in range(1, steps + 1):
                    q = (here[0] + (p[0] - here[0]) * k / steps, here[1] + (p[1] - here[1]) * k / steps,
                         here[2] + (p[2] - here[2]) * k / steps)
                    prev = here if k == 1 else qprev
                    self.send(g1(*q, feed_for(self.cfg, prev, q)))
                    self.wait()
                    dist += math.dist(prev, q)
                    qprev = q
                    self.pos = q
                    if self.touched():
                        if on_touch:
                            on_touch(q)
                        self.where()
                        return {"reached": False, "touched_at": q, "segments": segs, "distance_mm": dist}
            else:
                self.send(g1(*p, feed_for(self.cfg, here, p)))
                self.wait()
                dist += math.dist(here, p)
                self.pos = p
            here = p
        self.where()
        return {"reached": True, "touched_at": None, "segments": segs, "distance_mm": dist}

    def set_position(self, x: float, y: float, z: float) -> None:
        """G92: tell the printer where the nozzle is now (after measuring it by hand). Moves nothing."""
        self.send(f"G92 X{x:.3f} Y{y:.3f} Z{z:.3f}")
        self.where()

    def home(self, axes: str = "") -> None:
        """G28. Only from the --home flag, with a typed confirmation. See the warning in main()."""
        self.send(("G28 " + " ".join(axes.upper())).strip(), timeout=max(self.cfg.move_timeout_s, 240))
        self.where()


# ----------------------------------------------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------------------------------------------

HOME_WARNING = """
WARNING: homing the Prusa MK3S drives the nozzle DOWN to the bed to probe it (the PINDA probe needs the nozzle
about 1 mm above the sheet). With the steel pin hanging below the nozzle, the pin hits the bed first and can bend,
crack the sheet or skip the Z motors. Home ONLY with the pin removed, or home X and Y only (--home-axes XY) with
the nozzle already raised well above everything on the deck (move it up first from the printer's own menu).
"""


def build_config(args) -> RigConfig:
    cfg = RigConfig.load(args.config) if args.config else RigConfig()
    for name in ("port", "baud", "z_floor_mm", "travel_z_mm", "pin_length_mm", "feed_xy", "feed_z"):
        val = getattr(args, name, None)
        if val is not None:
            setattr(cfg, name, val)
    cfg.check()
    return cfg


def add_rig_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--config", help="rig settings JSON (see hardware/rig.example.json)")
    p.add_argument("--port", help="serial port, e.g. /dev/cu.usbmodem14101 (see --list-ports)")
    p.add_argument("--baud", type=int)
    p.add_argument("--z-floor", dest="z_floor_mm", type=float, help="lowest nozzle Z allowed (default 100)")
    p.add_argument("--travel-z", dest="travel_z_mm", type=float, help="safe travel height (default 180)")
    p.add_argument("--pin-length", dest="pin_length_mm", type=float, help="measured pin length in mm")
    p.add_argument("--feed-xy", type=float, help="XY feedrate, mm/min (default 1200, capped at 3000)")
    p.add_argument("--feed-z", type=float, help="Z feedrate, mm/min (default 300, capped at 600)")
    p.add_argument("--dry-run", action="store_true", help="print the G-code; open no port")


def list_ports() -> None:
    from serial.tools import list_ports as lp
    ports = list(lp.comports())
    if not ports:
        print("no serial ports found")
    for p in ports:
        print(f"{p.device}\t{p.description}\t{p.hwid}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Cautious Prusa MK3S driver for the colony picker.")
    add_rig_args(p)
    p.add_argument("--list-ports", action="store_true", help="list serial ports and exit")
    p.add_argument("--where", action="store_true", help="print the nozzle position (M114)")
    p.add_argument("--endstops", action="store_true", help="print the endstop states (M119)")
    p.add_argument("--goto", nargs=3, type=float, metavar=("X", "Y", "Z"), help="move the nozzle (safe travel)")
    p.add_argument("--set-position", nargs=3, type=float, metavar=("X", "Y", "Z"),
                   help="G92: declare the nozzle's current position after measuring it by hand (moves nothing)")
    p.add_argument("--home", action="store_true", help="G28 homing; asks for confirmation (read the warning)")
    p.add_argument("--home-axes", default="", help="with --home: which axes, e.g. XY (default: all)")
    p.add_argument("--send", help="send one non-motion command, e.g. M115 (G0/G1/G28/G92 are refused here)")
    args = p.parse_args(argv)

    if args.list_ports:
        list_ports()
        return 0
    cfg = build_config(args)
    if args.send and re.match(r"^\s*(G0|G1|G2|G3|G28|G29|G92|G80|M112)\b", args.send, re.IGNORECASE):
        print("refused: use --goto, --set-position or --home for motion; --send is for queries only")
        return 2
    if args.goto:
        check_position(cfg, *args.goto)          # refuse before opening the port
    if args.home:
        print(HOME_WARNING)
        if not args.dry_run:
            answer = input("Is the pin removed (or the nozzle high and only X Y homed)? Type yes to home: ")
            if answer.strip().lower() != "yes":
                print("not homing")
                return 1
    with Printer(cfg, dry_run=args.dry_run) as pr:
        if args.home:
            pr.home(args.home_axes)
            print("position after homing:", pr.pos)
        if args.set_position:
            pr.set_position(*args.set_position)
            print("position now:", pr.pos)
        if args.where:
            print("nozzle at", pr.where())
        if args.endstops:
            print(json.dumps(pr.endstops(), indent=1))
        if args.send:
            for line in pr.send(args.send):
                print(line)
        if args.goto:
            result = pr.move_to(*args.goto)
            print(f"reached {pr.pos}; travelled {result['distance_mm']:.1f} mm")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("stopped (Ctrl-C); M112 was sent if a printer was connected")
        sys.exit(130)
    except (LimitError, PrinterError, ValueError) as e:
        print(f"refused: {e}")
        sys.exit(2)
