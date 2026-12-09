"""Record a demo run for mission control, using the real colony-picker sandbox (the nozzle_camera version).

This is NOT an AI agent. It is a short scripted story of seven experiments, written with the simulated deck's true
positions, so that the app can be shown on stage with no robot, no AI key and no network:

    1  look over the whole deck from high up          (photos)
    2  look closer at the agar dish                   (photos)
    3  look at the tube rack and the ethanol box      (photos)
    4  lower the pin onto the agar to find its height (stops on contact: a crash)
    5  dip the clean pin into each liquid to find the levels
    6  a first full attempt that goes too deep at the second colony (crash after three steps)
    7  the full protocol: all seven steps, back at the start

Each experiment is written exactly as BroadBox writes a lab folder: experiments/NNNN/request.json, the photos, then
report.json last, plus a line in experiments.jsonl with the request, the rationale and the report.

Run from the repository root (needs the broadbox package, numpy and pillow):

    uv run --with pillow python mission-control/demo_run.py            # writes mission-control/demo_run/lab
    uv run --with pillow python mission-control/demo_run.py --seed 11

The hidden settings come from sandboxes/colony-picker/private/variants.json (git-ignored). The recorded folder is
small and kept in git, so the demo works even without that file.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BOX = REPO / "sandboxes" / "colony-picker"


def load_sandbox():
    spec = importlib.util.spec_from_file_location("colony_sandbox", BOX / "sandbox.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def variant_settings(name="nozzle_camera"):
    public = next(v for v in json.loads((BOX / "sandbox.json").read_text())["variants"] if v["name"] == name)
    private = json.loads((BOX / "private" / "variants.json").read_text())[name]
    return {**private, **public["settings"]}


class Context:
    def __init__(self, variant, seed):
        self.variant, self._seed, self._n, self.log = variant, seed, 0, []

    def rng(self):
        self._n += 1
        return np.random.default_rng([self._seed, self._n])


def story(hidden, v):
    """The seven experiments: (rationale, moves). Moves are nozzle positions; "photo": True takes a photo."""
    start = list(map(float, v["start_mm"]))
    pin = hidden["pin"]
    ref = [m for m in hidden["reference"]["moves"]]
    # Drop the repeated last positions that fill a 200-step protocol.
    while len(ref) > 1 and (ref[-1]["x"], ref[-1]["y"], ref[-1]["z"]) == (ref[-2]["x"], ref[-2]["y"], ref[-2]["z"]):
        ref.pop()
    proto = [{"x": round(m["x"], 2), "y": round(m["y"], 2), "z": round(m["z"], 2)} for m in ref]
    travel = max(m["z"] for m in proto)
    dish = hidden["dish"]
    t1, t2 = (hidden["tubes"][n] for n in sorted(hidden["tubes"]))
    w = hidden["wash"]

    def P(x, y, z, photo=False):
        m = {"x": round(float(x), 2), "y": round(float(y), 2), "z": round(float(z), 2)}
        if photo:
            m["photo"] = True
        return m
    home = P(*start)

    survey = [P(x, y, 190, True) for y in (60, 150) for x in (40, 125, 210)]
    e1 = survey + [home]
    # Lower over the dish (nothing there is taller than its rim), so the colonies come out large.
    near = [P(dish[0] + dx, dish[1] + dy, 80, True) for dy in (-30, 0, 30) for dx in (-30, 0, 30)]
    e2 = [P(dish[0], dish[1], travel + 25)] + near + [P(start[0], start[1], travel + 25), home]
    e3 = [P(t1["xy"][0], t1["xy"][1], travel + 20, True), P(t2["xy"][0], t2["xy"][1], travel + 20, True),
          P(w["xy"][0], w["xy"][1], travel + 20, True), P(w["xy"][0], w["xy"][1] + 25, travel + 20, True), home]
    # A clear spot of agar: inside the dish, far from every colony.
    best, spot = -1.0, dish
    for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        for r in (12, 20, 28, 34):
            p = (dish[0] + r * np.cos(a), dish[1] + r * np.sin(a))
            gap = min(np.hypot(p[0] - c["x"], p[1] - c["y"]) for c in hidden["colonies"].values())
            if gap > best:
                best, spot = gap, p
    e4 = [P(spot[0], spot[1], travel), P(spot[0], spot[1], travel - 30, True), P(spot[0], spot[1], pin + 2.0)]
    e5 = []
    for t in (t1, t2):
        e5 += [P(t["xy"][0], t["xy"][1], travel), P(t["xy"][0], t["xy"][1], t["liquid"] + pin - 3.0),
               P(t["xy"][0], t["xy"][1], travel)]
    e5 += [P(w["xy"][0], w["xy"][1], travel), P(w["xy"][0], w["xy"][1], w["liquid"] + pin - 3.0),
           P(w["xy"][0], w["xy"][1], travel), home]
    # The first full attempt: right until the second pick, where it goes 3 mm too deep.
    e6 = [dict(m) for m in proto]
    e6[10]["z"] = round(e6[10]["z"] - 3.0, 2)
    e6 = e6[:12]
    e7 = [dict(m) for m in proto]
    for k in (1, 4, 10, 13):          # photos at each pick and each dip
        e7[k]["photo"] = True
    return [
        ("Look over the whole deck from high up, to find the dish, the tube rack and the ethanol box.", e1),
        ("Look closer at the agar dish to find the colonies and pick two with space around them.", e2),
        ("Look down on the two tubes and the ethanol box to find their openings.", e3),
        ("Lower the pin slowly onto a bare patch of agar: where it stops gives the agar height.", e4),
        ("Dip the clean pin into each tube and the ethanol to learn the liquid levels.", e5),
        ("First full attempt: pick, tube one, wash, then the second colony.", e6),
        ("The whole protocol, with photos at each pick and each dip.", e7),
    ]


def write(out: Path, seed: int) -> Path:
    sb = load_sandbox()
    v = variant_settings()
    world = sb.instances(seed, v)
    hidden = world["hidden"]
    lab = out / "lab"
    if lab.exists():
        shutil.rmtree(lab)
    (lab / "experiments").mkdir(parents=True)
    (lab / "public").mkdir()
    (lab / "public" / "public.json").write_text(json.dumps({**world["public"], **{k: v[k] for k in (
        "start_mm", "grid_x_mm", "grid_y_mm")}}) + "\n")
    ctx = Context(v, seed)
    t0 = datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc)
    log = []
    for n, (why, moves) in enumerate(story(hidden, v), start=1):
        report = sb.oracle({"moves": moves}, hidden, ctx)
        base = lab / "experiments" / f"{n:04d}"
        base.mkdir()
        (base / "request.json").write_text(json.dumps({"moves": moves}) + "\n")

        def save(f):
            (base / f.name).write_bytes(f.content)
            return f"lab/experiments/{n:04d}/{f.name}"
        for ph in report.get("photos", []):
            ph["image"] = save(ph["image"])
        if report.get("end_photo") is not None:
            report["end_photo"] = save(report["end_photo"])
        (base / "report.json").write_text(json.dumps(report) + "\n")
        log.append({"experiment": n, "at": (t0 + timedelta(minutes=3 * n)).isoformat(), "request": {"moves": moves},
                    "rationale": why, "cost": 1, "report": report})
        steps = sb.milestones([(k, w) for k, w, _, _ in sb.trace(hidden, v, moves)[0] if k != "agar"],
                              sorted(hidden["tubes"]))
        print(f"experiment {n}: {len(moves)} moves, crashed_in_move={report['crashed_in_move']}, "
              f"{len(report.get('photos', []))} photos, steps {steps[0]}/6, events "
              f"{[e['event'] for e in report['events']]}")
    (lab / "experiments.jsonl").write_text("".join(json.dumps(line) + "\n" for line in log))
    (out / "README.txt").write_text(
        "A recorded demo run for mission control, written by demo_run.py with the colony-picker sandbox's "
        f"nozzle_camera version (seed {seed}). It is a scripted story, not an AI agent's run.\n")
    return lab


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--out", default=str(HERE / "demo_run"))
    a = p.parse_args(argv)
    lab = write(Path(a.out), a.seed)
    print(f"Wrote {lab}")


if __name__ == "__main__":
    sys.exit(main())
