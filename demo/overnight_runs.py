"""Parse the BroadBox overnight runs folder: for every run and every experiment, the protocol steps reached (0-7, by
the sandbox's own step rule), whether it crashed, the nozzle travel of the request, and the photos/credits spent.
Writes demo/overnight_runs.json."""
import json, re, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sandboxes" / "colony-picker"))
import sandbox as S  # noqa: E402

D = Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/trehman/Downloads/BroadBox overnight runs - E. Colinators")
START = np.array([240.0, 105.0, 180.0])


def kinds(events):
    out = []
    for e in events:
        t = e["event"]
        m = re.search(r"colony (C\d+)", t)
        if m:
            out.append(("pick", m.group(1)))
        elif "liquid in" in t:
            out.append(("dip", t.split("liquid in ")[-1].strip()))
        elif "ethanol" in t:
            out.append(("wash", None))
    return out


def travel(moves):
    pos, d = START, 0.0
    for m in moves:
        q = np.array([m["x"], m["y"], m["z"]], float)
        d += float(np.linalg.norm(q - pos)); pos = q
    return d


runs = []
for folder in sorted(p for p in D.iterdir() if p.is_dir() and p.name.startswith("Variant")):
    variant, config = re.match(r"Variant (\S+) - (.*)", folder.name).groups()
    exps = [json.loads(l) for l in open(folder / "experiments.jsonl") if l.strip()] if (folder / "experiments.jsonl").exists() else []
    rows = []
    for e in exps:
        r = e.get("report") or {}
        moves = (e.get("request") or {}).get("moves", [])
        done, pure = S.milestones(kinds(r.get("events", [])), ["T1", "T2"])
        crashed = r.get("crashed_in_move") is not None
        end = np.array(r.get("final_position") or [0, 0, 0], float)
        if done == 6 and not crashed and np.linalg.norm(end - START) <= 1.0:
            done = 7
        rows.append({"n": e["experiment"], "steps": done, "crashed": crashed, "pure": pure, "moves": len(moves),
                     "travel_mm": round(travel(moves), 1), "cost": e.get("cost")})
    nb = (folder / "notebook.md").read_text() if (folder / "notebook.md").exists() else ""
    runs.append({"variant": variant, "config": config, "experiments": rows, "notebook_chars": len(nb)})
json.dump(runs, open(ROOT / "demo" / "overnight_runs.json", "w"), indent=1)
for r in runs:
    ex = r["experiments"]
    print(f'{r["variant"]:14s} {r["config"][:44]:44s} exps {len(ex):2d} crashes {sum(x["crashed"] for x in ex):2d} '
          f'best steps {max([x["steps"] for x in ex] or [0])} first full at {next((x["n"] for x in ex if x["steps"] == 7), "-")}')
