"""What the screen shows at one moment of a run: shared by the live web page and the GIF export.

A run is a list of experiments. At any moment one experiment is "current" and only its first `revealed` moves have
been shown; the earlier experiments are shown whole and the later ones not at all.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from protocol import STEPS, Experiment

HERE = Path(__file__).resolve().parent
GENERIC_CAMERA = {"dx": 0.0, "dy": 0.0, "turn_deg": 0.0, "hfov_deg": 78.0, "lens_mm": 0.0, "image_px": [800, 600],
                  "source": "generic guess (camera mount unknown)"}


def camera_geometry(overrides: dict | None = None) -> dict:
    """How to place a nozzle-camera photo on the deck map. Only used for drawing. Taken from the rig's nominal
    camera mount in the git-ignored private settings when that file is present, else a generic guess; command
    line values win."""
    cam = dict(GENERIC_CAMERA)
    f = HERE.parent / "sandboxes" / "colony-picker" / "private" / "variants.json"
    try:
        v = json.loads(f.read_text(encoding="utf-8")).get("nozzle_camera", {})
        if v:
            off = v.get("ncam_offset_nominal_mm", [0, 0])
            cam.update(dx=float(off[0]), dy=float(off[1]), turn_deg=float(v.get("ncam_base_turn_deg", 0)),
                       hfov_deg=float(sum(v.get("ncam_hfov_deg", [78, 78])) / 2),
                       lens_mm=float(sum(v.get("ncam_lens_above_nozzle_mm", [0, 0])) / 2),
                       source="the rig's nominal camera mount (private settings file)")
    except (OSError, ValueError, TypeError, IndexError):
        pass
    for k, val in (overrides or {}).items():
        if val is not None:
            cam[k] = val
            cam["source"] = "command line"
    return cam


def footprint_mm(cam: dict, nozzle_z: float) -> list:
    """Width and height in mm of the bed area a photo covers, with the nozzle at printer Z `nozzle_z`."""
    depth = max(5.0, float(nozzle_z) + cam["lens_mm"])
    w = 2 * depth * math.tan(math.radians(cam["hfov_deg"]) / 2)
    iw, ih = cam.get("image_px", [800, 600])
    return [w, w * ih / iw]


def snapshot(exps: list[Experiment], cur: int, revealed: int, budget: int, start, cam: dict, url=str) -> dict:
    """The run as it stands with experiments before index `cur` complete and experiment `cur` shown up to move
    `revealed`. `url(path)` turns a photo's file into what the page loads."""
    shown = []
    for i, e in enumerate(exps[:cur + 1] if exps else []):
        r = e.executed if i < cur else max(0, min(revealed, e.executed))
        finished = i < cur or r >= e.executed
        crash_shown = e.crashed_in_move is not None and r >= e.crashed_in_move
        photos = [{"move": p["move"], "nozzle": p["nozzle"], "url": url(p["file"]), "file": str(p["file"]),
                   "footprint": footprint_mm(cam, p["nozzle"][2]) if p.get("nozzle") else None}
                  for p in e.photos if p["move"] <= r]
        end = None
        if finished and e.end_photo:
            fin = e.path[-1]
            end = {"move": e.executed, "nozzle": fin, "url": url(e.end_photo), "file": str(e.end_photo),
                   "footprint": footprint_mm(cam, fin[2])}
        path = e.path[:r + 1]
        shown.append({
            "n": e.number, "rationale": e.rationale, "moves_requested": len(e.moves), "executed": e.executed,
            "revealed": r, "finished": finished, "path": path,
            "distance": round(sum(math.dist(a, b) for a, b in zip(path, path[1:])), 1),
            "events": [{k: ev.get(k) for k in ("move", "event", "nozzle_z", "kind", "what")}
                       for ev in e.events if (ev.get("move") or 0) <= r],
            "crashed_in_move": e.crashed_in_move if crash_shown else None,
            "final": e.final if finished else None,
            "photos": photos, "end_photo": end,
            "steps": [s for s in e.steps if s["move"] <= r and (s["id"] != "park" or finished)],
        })
    current = shown[-1] if shown else None
    best = max(shown, key=lambda s: (len(s["steps"]), s["n"]), default=None) if shown else None
    steps = []
    done_ids = {s["id"]: s for s in (current["steps"] if current else [])}
    nxt = len(done_ids)
    for i, (sid, label) in enumerate(STEPS):
        if sid in done_ids:
            state, what = "done", done_ids[sid].get("what")
        elif current and i == nxt and current["crashed_in_move"] is not None:
            state, what = "crash", None
        elif current and i == nxt and not current["finished"]:
            state, what = "active", None
        else:
            state, what = "pending", None
        steps.append({"id": sid, "label": label, "state": state, "what": what})
    latest = None
    for s in reversed(shown):
        cands = s["photos"] + ([s["end_photo"]] if s["end_photo"] else [])
        if cands:
            p = max(cands, key=lambda p: p["move"])
            latest = {**p, "experiment": s["n"]}
            break
    complete = next((s["n"] for s in shown if any(st["id"] == "park" for st in s["steps"])), None)
    return {
        "experiments": shown,
        "current": current["n"] if current else None,
        "steps": steps,
        "best": {"steps": len(best["steps"]), "experiment": best["n"]} if best and best["steps"] else None,
        "complete_in": complete,
        "totals": {"used": sum(1 for s in shown if s["finished"]) if shown else 0, "budget": budget,
                   "distance_mm": round(sum(s["distance"] for s in shown), 1),
                   "photos": sum(len(s["photos"]) + (1 if s["end_photo"] else 0) for s in shown),
                   "crashes": sum(1 for s in shown if s["crashed_in_move"] is not None)},
        "latest_photo": latest, "start": list(start), "camera": cam,
    }
