"""VerifyBench: how often does the Step Verifier get it right, against physical ground truth?

For each simulated deck (nozzle-camera version) it renders the nozzle-camera frame at the bottom of eight kinds of
move, half of them faulty, and takes the truth from the simulation's own physics: the move is replayed and the step
counts as done only if the sandbox reports the expected event (a pick, a dip into the tube's liquid, the ethanol)
with no crash. Every judge sees only the frame and the step's name.

  uv run --with pillow python mission-control/verifybench.py [n_decks] [--model claude-opus-5-5 ...]

Writes mission-control/verifybench_results.json, mission-control/verifybench.html and the frames in
mission-control/verifybench_frames/. Needs the sandbox's hidden settings file (private/variants.json) to build decks.
"""
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
BOX = HERE.parent / "sandboxes" / "colony-picker"
sys.path.insert(0, str(BOX))
sys.path.insert(0, str(HERE))
import sandbox as S  # noqa: E402
import verify  # noqa: E402

CFG = json.load(open(BOX / "sandbox.json"))
VAR = next(v for v in CFG["variants"] if v["name"] == "nozzle_camera")
V = {**VAR["settings"], **json.load(open(BOX / "private" / "variants.json"))["nozzle_camera"]}

CASES = [  # (case, step, what the frame shows)
    ("pick_ok", "pick", "pin tip pushed into a colony"),
    ("pick_missed", "pick", "pin tip pushed into bare agar, no colony"),
    ("dip_ok", "dip", "pin tip down in tube T1's liquid"),
    ("dip_hover", "dip", "pin tip stopped 3 mm above tube T1's rim"),
    ("dip_short", "dip", "pin tip inside tube T1 but above the liquid"),
    ("dip_beside", "dip", "pin lowered beside the tube, over the rack"),
    ("rinse_ok", "rinse", "pin tip down in the ethanol"),
    ("rinse_skipped", "rinse", "pin over the agar dish instead of the ethanol"),
]


def bare_agar(h, rng):
    for _ in range(2000):
        r, a = 30 * np.sqrt(rng.uniform()), rng.uniform(0, 2 * np.pi)
        x, y = h["dish"][0] + r * np.cos(a), h["dish"][1] + r * np.sin(a)
        if all(np.hypot(x - c["x"], y - c["y"]) > c["r"] + 4 for c in h["colonies"].values()):
            return x, y
    raise RuntimeError("no bare agar found")


def tip_target(h, case, rng):
    t1, w = h["tubes"]["T1"], h["wash"]
    big = max(h["colonies"].values(), key=lambda c: c["r"])
    s = h["surface"]
    return {"pick_ok": (big["x"], big["y"], s - 1.0),
            "pick_missed": (*bare_agar(h, rng), s - 1.0),
            "dip_ok": (*t1["xy"], t1["liquid"] - 1.0),
            "dip_hover": (*t1["xy"], t1["rim"] + 3.0),
            "dip_short": (*t1["xy"], t1["liquid"] + 3.0),
            "dip_beside": (t1["xy"][0], t1["xy"][1] + 12.0, V["rack_top_mm"] + 2.0),
            "rinse_ok": (*w["xy"], w["liquid"] - 1.0),
            "rinse_skipped": (h["dish"][0], h["dish"][1], s + 20.0)}[case]


def truth(h, step, x, y, z_tip):
    """Replay a vertical move from high above to the target and read the sandbox's own events."""
    pin = h["pin"]
    moves = [{"x": x, "y": y, "z": 195.0}, {"x": x, "y": y, "z": z_tip + pin}]
    events, crash = S.run_protocol(h, V, [dict(m, step=k + 1) for k, m in enumerate(moves)])
    want = {"pick": "pick", "dip": "dip", "rinse": "wash"}[step]
    hit = any(k == want and (step != "dip" or w == "T1") for k, w in events)
    return bool(hit and not crash)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 10
    models = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--model"]
    out_dir = HERE / "verifybench_frames"
    out_dir.mkdir(exist_ok=True)
    rows = []
    client = None
    if any(not m.startswith("cli:") for m in models):
        try:
            import anthropic
            client = anthropic.Anthropic()
        except Exception as e:  # no SDK or no credentials
            print("API model judges skipped:", type(e).__name__)
            models = [m for m in models if m.startswith("cli:")]
    for seed in range(1, n + 1):
        h = S.instances(seed, V)["hidden"]
        rng = np.random.default_rng(seed)
        for case, step, what in CASES:
            x, y, z = tip_target(h, case, rng)
            png = S.render_nozzle_photo(h, V, x, y, z + h["pin"])
            name = f"seed{seed:02d}_{case}.png"
            (out_dir / name).write_bytes(png)
            row = {"seed": seed, "case": case, "step": step, "what": what, "frame": f"verifybench_frames/{name}",
                   "done": truth(h, step, x, y, z), "judges": {}}
            t0 = time.perf_counter()
            row["judges"]["rule"] = {**verify.rule_verdict(png, step), "seconds": time.perf_counter() - t0}
            for m in models:
                t0 = time.perf_counter()
                v = (verify.cli_verdict(str(out_dir / name), step, m[4:]) if m.startswith("cli:")
                     else verify.model_verdict(png, step, m, client))
                row["judges"][m] = {**v, "seconds": time.perf_counter() - t0}
                if v and v.get("verdict") is None:
                    print(f"{m}: {v['reason']}; skipping this judge from now on")
                    models = [x for x in models if x != m]
            rows.append(row)
    summary = {}
    judges = sorted({j for r in rows for j in r["judges"]})
    for j in judges:
        scored = [r for r in rows if r["judges"].get(j, {}).get("verdict")]
        if not scored:
            continue                                          # this judge could not run
        cm = {f"{'done' if d else 'not done'} -> {v}": sum(1 for r in scored if r["done"] == d and r["judges"][j]["verdict"] == v)
              for d in (True, False) for v in ("green", "amber", "red")}
        correct = sum(1 for r in scored if (r["judges"][j]["verdict"] == "green") == r["done"])
        missed_faults = sum(1 for r in scored if not r["done"] and r["judges"][j]["verdict"] == "green")
        summary[j] = {"frames": len(scored), "accuracy": correct / max(1, len(scored)),
                      "faults_passed_as_green": missed_faults,
                      "faults": sum(1 for r in scored if not r["done"]),
                      "mean_seconds": float(np.mean([r["judges"][j]["seconds"] for r in scored])) if scored else None,
                      "confusion": cm,
                      "by_case": {c: f"{sum(1 for r in scored if r['case'] == c and (r['judges'][j]['verdict'] == 'green') == r['done'])}"
                                     f"/{sum(1 for r in scored if r['case'] == c)}" for c, _, _ in CASES}}
    (HERE / "verifybench_results.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    write_html(summary, rows)
    print(json.dumps(summary, indent=1))


def write_html(summary, rows):
    def esc(s):
        return str(s).replace("&", "&amp;").replace("<", "&lt;")
    cases = []
    for case, step, what in CASES:
        r = next(x for x in rows if x["case"] == case)
        j = r["judges"]["rule"]
        cases.append(f'<figure><img src="{r["frame"]}" alt="{esc(what)}"><figcaption><b>{esc(what)}</b><br>'
                     f'Truth: step {"done" if r["done"] else "not done"}. Rule judge: <span class="{j["verdict"]}">'
                     f'{j["verdict"]}</span>, {esc(j["reason"])}</figcaption></figure>')
    tables = []
    for j, s in summary.items():
        rows_html = "".join(f"<tr><td>{c}</td><td>{s['by_case'][c]}</td></tr>" for c, _, _ in CASES)
        cm = s["confusion"]
        tables.append(f"""<h3>{esc(j)}</h3>
<p>{s['frames']} frames; {s['accuracy']:.0%} judged right (green when the step was done, amber or red when it was
not); {s['faults_passed_as_green']} of {s['faults']} faulty frames passed as green; {s['mean_seconds']:.3f} s per frame.</p>
<table><tr><th></th><th>green</th><th>amber</th><th>red</th></tr>
<tr><th>step done</th><td>{cm['done -> green']}</td><td>{cm['done -> amber']}</td><td>{cm['done -> red']}</td></tr>
<tr><th>step not done</th><td>{cm['not done -> green']}</td><td>{cm['not done -> amber']}</td><td>{cm['not done -> red']}</td></tr></table>
<table><tr><th>Kind of frame</th><th>Judged right</th></tr>{rows_html}</table>""")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>VerifyBench</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{{font:16px/1.5 -apple-system,Helvetica,Arial,sans-serif;max-width:1080px;margin:0 auto;padding:24px 16px;color:#172019;background:#f4f6f2}}
h1{{font-size:2rem;margin:.2em 0}} table{{border-collapse:collapse;margin:12px 0}} td,th{{border:1px solid #c9d0c6;padding:6px 10px;text-align:left}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}} figure{{margin:0}} img{{width:100%;border-radius:4px}}
figcaption{{font-size:.85rem}} .green{{color:#1a7f37;font-weight:700}} .amber{{color:#b45309;font-weight:700}} .red{{color:#c62828;font-weight:700}}
</style></head><body>
<h1>VerifyBench: did the step really happen?</h1>
<p>Each frame is what the camera beside the nozzle sees at the bottom of a move. Half the moves are faulty. The truth
comes from the simulation's physics, not from a person labelling frames: the move is replayed and the step counts as
done only if the sandbox reports the pick, the dip into the tube's liquid or the ethanol, with no crash.</p>
{''.join(tables)}
<h2>What each kind of frame looks like</h2><div class="grid">{''.join(cases)}</div>
<h2>What this does and does not show</h2>
<p>The rule judge reads flat simulated colours, so its score is an upper bound for real camera images. Some faults
cannot be seen from above at all: a tip that is inside the tube but stops above the liquid looks the same as one in
the liquid, and only a touch sensor or the morning-after tube check can tell them apart. The vision-model judges
are listed only when the benchmark could call the API.</p>
</body></html>"""
    (HERE / "verifybench.html").write_text(html)


if __name__ == "__main__":
    main()
