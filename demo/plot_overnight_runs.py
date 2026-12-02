"""Experiment-by-experiment map of the BroadBox overnight runs (needs demo/overnight_runs.json from overnight_runs.py).

One row per run, one cell per experiment: the cell's shade is how many of the seven protocol steps that experiment
reached before it ended (darker = further), a cross marks an experiment that crashed, and the number at the end of
the row is the distance of the protocol the agent finally handed in (BroadBox's score; lower is better).

  python demo/plot_overnight_runs.py -> demo/media/overnight_runs_steps_map.png (+ .pdf)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
runs = json.load(open(HERE / "overnight_runs.json"))
SCORE = {  # handed-in distance from the organizers' results update of Dec 2, 10:38 AM (100,000 = failed protocol)
    ("image_only", "Claude Opus 5.5, maximum effort (Claude Code)"): 969, ("image_only", "GPT-6 Astra, maximum effort (Codex)"): 976,
    ("image_only", "Claude Opus 5.5, low effort (Claude Code)"): 1115, ("image_only", "GPT-6 Astra, low effort (Codex)"): 987,
    ("image_only", "DeepSeek V4.1 Flash (OpenCode)"): 1050, ("image_only", "Claude Sonnet 5.5, maximum effort (Claude Code)"): 980,
    ("image_only", "Claude Sonnet 5.5, low effort (Claude Code)"): 1362, ("image_only", "Gemini 4 Neon, low effort (Antigravity CLI)"): 1029,
    ("image_only", "Gemini 4 Neon, maximum effort (Antigravity CLI)"): 967, ("image_only", "GPT-6.2 Sol, maximum effort (Codex)"): 970,
    ("image_only", "GPT-6.2 Sol, low effort (Codex)"): 992, ("image_only", "GPT-6.2 Astra, maximum effort (Codex)"): 970,
    ("image_only", "GPT-6.2 Astra, low effort (Codex)"): 976, ("image_only", "GLM-5.3, maximum effort (OpenCode)"): 1065,
    ("image_only", "Gemini 4 Carbon, low effort (Antigravity CLI)"): 1039, ("image_only", "gpt-oss-120b (OpenCode)"): 100000,
    ("heights_given", "Claude Opus 5.5, maximum effort (Claude Code)"): 975, ("heights_given", "GPT-6 Astra, maximum effort (Codex)"): 969,
    ("heights_given", "Claude Opus 5.5, low effort (Claude Code)"): 1213, ("heights_given", "GPT-6 Astra, low effort (Codex)"): 976,
    ("heights_given", "DeepSeek V4.1 Flash (OpenCode)"): 1021, ("heights_given", "Claude Sonnet 5.5, maximum effort (Claude Code)"): 976,
    ("heights_given", "Claude Sonnet 5.5, low effort (Claude Code)"): 1145, ("heights_given", "Gemini 4 Neon, low effort (Antigravity CLI)"): 997,
    ("heights_given", "Gemini 4 Neon, maximum effort (Antigravity CLI)"): 971, ("heights_given", "GPT-6.2 Sol, maximum effort (Codex)"): 970,
    ("heights_given", "GPT-6.2 Astra, maximum effort (Codex)"): 969, ("heights_given", "GPT-6.2 Astra, low effort (Codex)"): 970,
    ("heights_given", "GLM-5.3, maximum effort (OpenCode)"): 1124, ("heights_given", "Gemini 4 Carbon, low effort (Antigravity CLI)"): 997,
    ("heights_given", "gpt-oss-120b (OpenCode)"): 100000}
# Sequential single hue (dataviz reference blue ramp), 0 steps lightest, 7 steps darkest; empty = surface.
RAMP = ["#eef4fc", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
INK, MUTED = "#191919", "#666666"
# --slide: same figure, drawn smaller so its text stays legible in the 4.92 x 2.42 in box on the pitch slide
SLIDE = "--slide" in sys.argv
F = 11.0 / 9 if SLIDE else 1.0                     # text grows from 9 pt to 11 pt...
M = 0.7 if SLIDE else 1.0                         # cells are smaller on the slide figure, so crosses and gaps shrink
SIZE = (7.0, 3.44) if SLIDE else (13.5, 6.6)       # ...on a figure the slide shrinks by 0.70, so about 7.7 pt on the slide

plt.rcParams.update({"font.family": "Arial", "font.size": 9 * F})
fig, axes = plt.subplots(1, 2, figsize=SIZE, layout="constrained")
if SLIDE:
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.03)
for ax, variant, title in zip(axes, ("image_only", "heights_given"), ("Image only", "Heights given")):
    rs = [r for r in runs if r["variant"] == variant]
    rs.sort(key=lambda r: (SCORE.get((variant, r["config"]), 10**6), len(r["experiments"])))
    grid = np.full((len(rs), 20), -1.0)
    for i, r in enumerate(rs):
        for e in r["experiments"]:
            if e["n"] <= 20:
                grid[i, e["n"] - 1] = e["steps"]
    masked = np.ma.masked_less(grid, 0)
    ax.imshow(masked, cmap=ListedColormap(RAMP), vmin=-0.5, vmax=7.5, aspect="auto", interpolation="nearest")
    for i, r in enumerate(rs):
        for e in r["experiments"]:
            if e["crashed"] and e["n"] <= 20:
                ax.plot(e["n"] - 1, i, marker="x", ms=5.5 * M, mew=1.4 * M, color="white" if e["steps"] >= 4 else INK)
        sc = SCORE.get((variant, r["config"]))
        ax.text(20.0, i, ("failed" if sc == 100000 else f"{sc:,} mm") if sc else "no score", va="center", ha="left", fontsize=8.5 * F,
                color=INK if sc and sc < 100000 else MUTED)
    ax.set_yticks(range(len(rs)), [r["config"].replace(" (Claude Code)", "").replace(" (Codex)", "").replace(" (OpenCode)", "")
                                   .replace(" (Antigravity CLI)", "").replace("maximum effort", "max").replace("low effort", "low")
                                   for r in rs])
    ax.set_xticks(range(0, 20, 4 if SLIDE else 2), [str(k) for k in range(1, 21, 4 if SLIDE else 2)])
    ax.set_xlim(-0.5, 22.5)
    ax.set_xlabel("Experiment number (budget 20)")
    ax.set_title(f"{title}: {len(rs)} runs", loc="left", fontweight="bold", fontsize=11 * F, color=INK)
    ax.tick_params(length=0, colors=MUTED, labelcolor=INK)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-0.5, 20, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(rs), 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.5 * M)
    ax.tick_params(which="minor", length=0)
    ax.text(20.0, -1.0, "handed in", ha="left", va="center", fontsize=8.5 * F, color=MUTED)

handles = [plt.Rectangle((0, 0), 1, 1, color=RAMP[k], label=f"{k}") for k in range(8)]
handles.append(plt.Line2D([], [], marker="x", ls="", color=INK, mew=1.4 * M, ms=6 * M, label="crashed"))
fig.legend(handles=handles, loc="outside upper center", ncol=9, frameon=False, fontsize=9 * F,
           title="Protocol steps reached in that experiment (of 7)", title_fontsize=9 * F,
           **(dict(handlelength=1.0, columnspacing=0.8, handletextpad=0.4, borderpad=0.1) if SLIDE else {}))
if SLIDE:  # start each panel title at the left edge of its run labels, so it clears the "handed in" header
    fig.canvas.draw()
    for ax in axes:
        left = min(t.get_window_extent().x0 for t in ax.get_yticklabels())
        ax._left_title.set_x(ax.transAxes.inverted().transform((left, 0))[0])
out = HERE / "media" / ("overnight_runs_steps_map_slide" if SLIDE else "overnight_runs_steps_map")
box = None if SLIDE else "tight"   # the slide version keeps the exact 2.03 : 1 shape of the slide's picture box
fig.savefig(out.with_suffix(".png"), dpi=400 if SLIDE else 300, bbox_inches=box)
fig.savefig(out.with_suffix(".pdf"), bbox_inches=box)
print(out.with_suffix(".png"))
