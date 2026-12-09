"""Reading a BroadBox colony-picker lab folder: experiments, events, the seven protocol steps and plain sentences.

The step logic mirrors `milestones()` in sandboxes/colony-picker/sandbox.py (read, not imported): the protocol
advances only on the step it expects next, a dip counts only when the pin carries exactly the colony just picked,
and a wash empties the pin. The seventh step, back at the start, needs all six before it, no crash, and the nozzle
ending within the park tolerance of the start position.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

STEPS = [
    ("pick1", "Pick colony 1"),
    ("dip1", "Into tube 1"),
    ("wash1", "Wash in ethanol"),
    ("pick2", "Pick colony 2"),
    ("dip2", "Into tube 2"),
    ("wash2", "Wash again"),
    ("park", "Back at start"),
]
DEFAULT_START = [240.0, 105.0, 180.0]
PARK_TOLERANCE_MM = 1.0
NUMBER_WORDS = {"T1": "tube one", "T2": "tube two"}

_PICK = re.compile(r"picked up colony (\S+)")
_DIP = re.compile(r"entered the liquid in (\S+)")


def parse_event(text: str):
    """(kind, what) from a report's event sentence: pick, dip, wash, agar, or other."""
    t = (text or "").strip().rstrip(".")
    m = _PICK.search(t)
    if m:
        return "pick", m.group(1)
    m = _DIP.search(t)
    if m:
        return "dip", m.group(1)
    if "ethanol" in t:
        return "wash", None
    if "agar" in t:
        return "agar", None
    return "other", None


@dataclass
class Experiment:
    number: int
    folder: Path
    moves: list = field(default_factory=list)          # requested nozzle positions
    events: list = field(default_factory=list)         # [{move, event, nozzle_z, kind, what}]
    crashed_in_move: int | None = None
    final: list | None = None
    photos: list = field(default_factory=list)         # [{move, nozzle, file}]
    end_photo: Path | None = None
    rationale: str | None = None
    path: list = field(default_factory=list)           # executed positions, path[0] = start
    steps: list = field(default_factory=list)          # [{id, label, move, detail, sentence}]
    distance: float = 0.0

    @property
    def executed(self) -> int:
        return len(self.path) - 1


def _resolve(lab: Path, exp_dir: Path, name) -> Path | None:
    if not name or not isinstance(name, str):
        return None
    for cand in (lab.parent / name, lab / name, exp_dir / Path(name).name):
        try:
            if cand.is_file():
                return cand.resolve()
        except OSError:
            pass
    return None


def load_experiment(lab: Path, exp_dir: Path, start, rationale=None) -> Experiment | None:
    """One experiment folder, or None while report.json is not there yet (BroadBox writes it last)."""
    rep = exp_dir / "report.json"
    if not rep.is_file():
        return None
    try:
        report = json.loads(rep.read_text(encoding="utf-8"))
        request = json.loads((exp_dir / "request.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    e = Experiment(number=int(exp_dir.name), folder=exp_dir, rationale=rationale)
    e.moves = [m for m in request.get("moves", []) if isinstance(m, dict)]
    e.crashed_in_move = report.get("crashed_in_move")
    e.final = report.get("final_position")
    for ev in report.get("events", []) or []:
        kind, what = parse_event(ev.get("event", ""))
        e.events.append({**ev, "kind": kind, "what": what})
    for ph in report.get("photos", []) or []:
        f = _resolve(lab, exp_dir, ph.get("image"))
        if f:
            e.photos.append({"move": int(ph.get("move", 0)), "nozzle": ph.get("nozzle"), "file": f})
    e.end_photo = _resolve(lab, exp_dir, report.get("end_photo"))
    # Older variants: a single top-down picture at the end.
    if not e.photos and not e.end_photo:
        e.end_photo = _resolve(lab, exp_dir, report.get("top_image"))
    # The path the nozzle actually took.
    executed = len(e.moves) if e.crashed_in_move is None else int(e.crashed_in_move)
    pts = [list(map(float, start))]
    for k in range(executed):
        m = e.moves[k]
        pts.append([float(m["x"]), float(m["y"]), float(m["z"])])
    if e.final and len(e.final) == 3 and e.crashed_in_move is not None:
        pts[-1] = list(map(float, e.final))
    e.path = pts
    e.distance = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    e.steps = milestones(e, start)
    return e


def milestones(e: Experiment, start) -> list:
    """The protocol steps this experiment reached, in order, each with the move it happened in."""
    done, picked, pin = 0, None, set()
    tubes: dict = {}
    names = sorted({ev["what"] for ev in e.events if ev["kind"] == "dip"} | {"T1", "T2"})[:2]
    first, second = names[0], names[1]
    out = []

    def add(i, move, what):
        sid, label = STEPS[i]
        out.append({"id": sid, "label": label, "index": i, "move": move, "what": what,
                    "sentence": sentence(sid, what)})
    for ev in e.events:
        kind, what = ev["kind"], ev["what"]
        if kind == "pick":
            pin.add(what)
        elif kind == "wash":
            pin = set()
        elif kind == "dip":
            tubes.setdefault(what, set())
            tubes[what] |= pin
            pin |= tubes[what]
        move = ev.get("move")
        if done == 0 and kind == "pick" and len(pin) == 1:
            done, picked = 1, what
            add(0, move, what)
        elif done == 1 and kind == "dip" and what == first and tubes.get(first) == {picked}:
            done = 2
            add(1, move, picked)
        elif done == 2 and kind == "wash":
            done = 3
            add(2, move, None)
        elif done == 3 and kind == "pick" and len(pin) == 1 and what != picked:
            done, picked = 4, what
            add(3, move, what)
        elif done == 4 and kind == "dip" and what == second and tubes.get(second) == {picked}:
            done = 5
            add(4, move, picked)
        elif done == 5 and kind == "wash":
            done = 6
            add(5, move, None)
    if done == 6 and e.crashed_in_move is None and e.final and len(e.final) == 3:
        if math.dist(list(map(float, e.final)), list(map(float, start))) <= PARK_TOLERANCE_MM + 0.3:
            add(6, len(e.moves), None)
    return out


def sentence(step_id: str, what) -> str:
    return {
        "pick1": f"Colony {what} picked.",
        "dip1": f"Colony {what} placed in tube one.",
        "wash1": "Pin washed in ethanol.",
        "pick2": f"Second colony, {what}, picked.",
        "dip2": f"Colony {what} placed in tube two.",
        "wash2": "Pin washed again.",
        "park": "Back at the start. All seven steps done. Protocol complete.",
    }[step_id]


def crash_sentence(e: Experiment) -> str:
    """A short sentence for a crash. The report gives only the move, so the cause is read from the events: an agar
    contact in that move means the pin went too deep; otherwise the pin or the camera hit something solid."""
    move = e.crashed_in_move
    last = [ev for ev in e.events if ev.get("move") == move]
    if any(ev["kind"] in ("agar", "pick") for ev in last):
        why = "the pin went too deep into the agar."
    else:
        why = "the pin or the camera hit something."
    return f"Crash in experiment {e.number} at move {move}: {why}"


def find_lab(path) -> Path:
    """Accept the agent's folder, its lab folder, or the experiments folder, and return the lab folder."""
    p = Path(path).expanduser().resolve()
    if p.name == "experiments" and p.is_dir():
        return p.parent
    if (p / "lab" / "experiments").is_dir() or (p / "lab").is_dir() and not (p / "experiments").is_dir():
        return p / "lab"
    return p


def latest_trial_lab() -> Path | None:
    """The newest ~/broadbox-trials/<run id>/lab, where `broadbox serve` puts an agent's lab folder."""
    root = Path.home() / "broadbox-trials"
    labs = [d / "lab" for d in root.glob("*") if (d / "lab").is_dir()] if root.is_dir() else []
    return max(labs, key=lambda p: p.stat().st_mtime) if labs else None


def read_start(lab: Path):
    for f in (lab / "public" / "start_mm.json", lab / "public" / "public.json", lab / "description.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, list) and len(d) == 3:
            return [float(v) for v in d]
        if isinstance(d, dict):
            for key in ("start_mm",):
                if isinstance(d.get(key), list) and len(d[key]) == 3:
                    return [float(v) for v in d[key]]
    return list(DEFAULT_START)


def read_rationales(lab: Path) -> dict:
    out = {}
    try:
        for line in (lab / "experiments.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(line)
                out[int(d["experiment"])] = d.get("rationale")
            except (ValueError, KeyError, TypeError):
                continue
    except OSError:
        pass
    return out


def scan(lab: Path, start, known: set) -> list:
    """Complete experiments in the lab folder that are not in `known`, in number order."""
    exp_root = lab / "experiments"
    if not exp_root.is_dir():
        return []
    why = None
    new = []
    for d in sorted(exp_root.iterdir()):
        if not (d.is_dir() and d.name.isdigit()) or int(d.name) in known:
            continue
        if why is None:
            why = read_rationales(lab)
        e = load_experiment(lab, d, start, why.get(int(d.name)))
        if e:
            new.append(e)
    return new
