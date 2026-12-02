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
SCORE = {  # handed-in distance from the organizers' results (only scored runs are listed there)
    ("image_only", "Claude Opus 5.5, maximum effort (Claude Code)"): 969, ("image_only", "GPT-6 Astra, maximum effort (Codex)"): 976,
    ("image_only", "Claude Opus 5.5, low effort (Claude Code)"): 1115, ("image_only", "GPT-6 Astra, low effort (Codex)"): 987,
    ("image_only", "DeepSeek V4.1 Flash (OpenCode)"): 1050, ("image_only", "Claude Sonnet 5.5, maximum effort (Claude Code)"): 980,
    ("image_only", "Claude Sonnet 5.5, low effort (Claude Code)"): 1362, ("image_only", "Gemini 4 Neon, low effort (Antigravity CLI)"): 1029,
    ("image_only", "Gemini 4 Neon, maximum effort (Antigravity CLI)"): 967, ("image_only", "GPT-6.2 Sol, maximum effort (Codex)"): 970,
    ("image_only", "GPT-6.2 Sol, low effort (Codex)"): 992, ("image_only", "GPT-6.2 Astra, maximum effort (Codex)"): 970,
    ("image_only", "GPT-6.2 Astra, low effort (Codex)"): 976,
    ("heights_given", "Claude Opus 5.5, maximum effort (Claude Code)"): 975, ("heights_given", "GPT-6 Astra, maximum effort (Codex)"): 969,
    ("heights_given", "Claude Opus 5.5, low effort (Claude Code)"): 1213, ("heights_given", "GPT-6 Astra, low effort (Codex)"): 976,
    ("heights_given", "DeepSeek V4.1 Flash (OpenCode)"): 1021, ("heights_given", "Claude Sonnet 5.5, maximum effort (Claude Code)"): 976,
    ("heights_given", "Claude Sonnet 5.5, low effort (Claude Code)"): 1145, ("heights_given", "Gemini 4 Neon, low effort (Antigravity CLI)"): 997,
    ("heights_given", "Gemini 4 Neon, maximum effort (Antigravity CLI)"): 971, ("heights_given", "GPT-6.2 Sol, maximum effort (Codex)"): 970,
    ("heights_given", "GPT-6.2 Astra, maximum effort (Codex)"): 969, ("heights_given", "GPT-6.2 Astra, low effort (Codex)"): 970}
# Sequential single hue (dataviz reference blue ramp), 0 steps lightest, 7 steps darkest; empty = surface.
RAMP = ["#eef4fc", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
INK, MUTED = "#191919", "#666666"
SLIDE = "--slide" in sys.argv          # sized for the 4.9 x 2.4 in box on the pitch slide
FS = dict(base=7.5, row=7.5, title=8.0, val=7.5, legend=7.5, mark=3.6, mew=1.0, grid=0.8) if SLIDE else \
    dict(base=9, row=9, title=11, val=8.5, legend=9, mark=5.5, mew=1.4, grid=1.5)

def short(c):
    """Slide labels: 'Claude Opus 5.5, maximum effort (Claude Code)' -> 'Opus 5.5 max'."""
    for tool in (" (Claude Code)", " (Codex)", " (OpenCode)", " (Antigravity CLI)"):
        c = c.replace(tool, "")
    return (c.replace("Claude ", "").replace(", maximum effort", " max").replace(", low effort", " low")
             .replace("DeepSeek V4.1 Flash", "DeepSeek Flash"))


plt.rcParams.update({"font.family": "Arial", "font.size": FS["base"]})
fig, axes = plt.subplots(1, 2, figsize=(4.92, 2.42) if SLIDE else (13.5, 6.6), layout="constrained")
if SLIDE:
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.04)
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
                ax.plot(e["n"] - 1, i, marker="x", ms=FS["mark"], mew=FS["mew"], color="white" if e["steps"] >= 4 else INK)
        sc = SCORE.get((variant, r["config"]))
        ax.text(23.2 if SLIDE else 20.0, i, (f"{sc:,}" if sc else "none") if SLIDE else (f"{sc:,} mm" if sc else "no score"),
                va="center", ha="right" if SLIDE else "left", fontsize=FS["val"],
                color=INK if sc else MUTED)
    ax.set_yticks(range(len(rs)), [short(r["config"]) if SLIDE else r["config"].replace(" (Claude Code)", "").replace(" (Codex)", "").replace(" (OpenCode)", "")
                                   .replace(" (Antigravity CLI)", "").replace("maximum effort", "max").replace("low effort", "low")
                                   for r in rs], fontsize=FS["row"])
    if SLIDE:
        ax.set_xticks([0, 4, 9, 14, 19], ["1", "5", "10", "15", "20"])
    else:
        ax.set_xticks(range(0, 20, 2), [str(k) for k in range(1, 21, 2)])
    ax.set_xlim(-0.5, 23.2 if SLIDE else 22.5)
    ax.set_xlabel("Experiment number" if SLIDE else "Experiment number (budget 20)", labelpad=1 if SLIDE else 4)
    ax.set_title(f"{title}, {len(rs)} runs" if SLIDE else f"{title}: {len(rs)} runs", loc="left", fontweight="bold", fontsize=FS["title"], color=INK, pad=2 if SLIDE else 6)
    ax.tick_params(length=0, colors=MUTED, labelcolor=INK, pad=1.5 if SLIDE else 3.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-0.5, 20, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(rs), 1), minor=True)
    ax.grid(which="minor", color="white", lw=FS["grid"])
    ax.tick_params(which="minor", length=0)
    ax.text(23.2 if SLIDE else 20.0, -1.0, "mm" if SLIDE else "handed in", ha="right" if SLIDE else "left", va="center", fontsize=FS["val"], color=MUTED)

handles = [plt.Rectangle((0, 0), 1, 1, color=RAMP[k], label=f"{k}") for k in range(8)]
if SLIDE:  # one line: an empty handle carries the legend's title on the left
    handles.insert(0, plt.Rectangle((0, 0), 1, 1, alpha=0, label="Steps reached (of 7):"))
handles.append(plt.Line2D([], [], marker="x", ls="", color=INK, mew=FS["mew"], ms=FS["mark"] + 1, label="crashed"))
fig.legend(handles=handles, loc="outside upper center", ncol=len(handles), frameon=False, fontsize=FS["legend"],
           title=None if SLIDE else "Protocol steps reached in that experiment (of 7)", title_fontsize=FS["legend"],
           handletextpad=0.3 if SLIDE else 0.8,
           handlelength=0.9 if SLIDE else 2.0, columnspacing=0.6 if SLIDE else 2.0, borderpad=0.1 if SLIDE else 0.4)
out = HERE / "media" / ("overnight_runs_steps_map_slide" if SLIDE else "overnight_runs_steps_map")
if SLIDE:  # start each panel title at the left edge of its run labels, clear of the "mm" header
    fig.canvas.draw()
    for ax in axes:
        left = min(t.get_window_extent().x0 for t in ax.get_yticklabels())
        ax._left_title.set_x(ax.transAxes.inverted().transform((left, 0))[0])
box = None if SLIDE else "tight"   # the slide version keeps the exact box size, so fonts are true points on the slide
fig.savefig(out.with_suffix(".png"), dpi=400 if SLIDE else 300, bbox_inches=box)
fig.savefig(out.with_suffix(".pdf"), bbox_inches=box)
print(out.with_suffix(".png"))
