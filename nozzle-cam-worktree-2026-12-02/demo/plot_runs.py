"""Distance travelled and experiments used, for every agent run we have.

Overnight BroadBox runs (version 1 of our sandbox, from the organizers' results email, Dec 2 8:49 AM) and our own
nozzle-camera trials (Claude Sonnet 5.5, Dec 2). Every run listed handed in a protocol that finished all seven steps,
so steps are constant (7 of 7) and are stated in the caption instead of plotted.

  python demo/plot_runs.py   ->  demo/media/agent_runs_distance_experiments.png (+ .pdf)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "media" / "agent_runs_distance_experiments"
# (configuration, family, effort, distance_mm, experiments)
IMAGE_ONLY = [
    ("Claude Opus 5.5", "Claude", "max", 969, 16), ("GPT-6 Astra", "GPT", "max", 976, 9),
    ("Claude Opus 5.5", "Claude", "low", 1115, 5), ("GPT-6 Astra", "GPT", "low", 987, 6),
    ("DeepSeek V4.1 Flash", "DeepSeek", "one", 1050, 12), ("Claude Sonnet 5.5", "Claude", "max", 980, 8),
    ("Claude Sonnet 5.5", "Claude", "low", 1362, 5), ("Gemini 4 Neon", "Gemini", "low", 1029, 7),
    ("Gemini 4 Neon", "Gemini", "max", 967, 20), ("GPT-6.2 Sol", "GPT", "max", 970, 6),
    ("GPT-6.2 Sol", "GPT", "low", 992, 13), ("GPT-6.2 Astra", "GPT", "max", 970, 5),
    ("GPT-6.2 Astra", "GPT", "low", 976, 7)]
HEIGHTS_GIVEN = [
    ("Claude Opus 5.5", "Claude", "max", 975, 7), ("GPT-6 Astra", "GPT", "max", 969, 15),
    ("Claude Opus 5.5", "Claude", "low", 1213, 3), ("GPT-6 Astra", "GPT", "low", 976, 9),
    ("DeepSeek V4.1 Flash", "DeepSeek", "one", 1021, 16), ("Claude Sonnet 5.5", "Claude", "max", 976, 13),
    ("Claude Sonnet 5.5", "Claude", "low", 1145, 9), ("Gemini 4 Neon", "Gemini", "low", 997, 6),
    ("Gemini 4 Neon", "Gemini", "max", 971, 6), ("GPT-6.2 Sol", "GPT", "max", 970, 7),
    ("GPT-6.2 Astra", "GPT", "max", 969, 7), ("GPT-6.2 Astra", "GPT", "low", 970, 9)]
NOZZLE = [  # our trials; budget 10 credits, each on its own hidden deck
    ("Claude Sonnet 5.5, trial 1", "Claude", "default", 1270, 7), ("Claude Sonnet 5.5, trial 2", "Claude", "default", 1090, 7),
    ("Claude Sonnet 5.5, seed 101", "Claude", "default", 1333, 6), ("Claude Sonnet 5.5, seed 102", "Claude", "default", 1229, 8),
    ("Claude Sonnet 5.5, seed 101 + rule", "Claude", "default", 1204, 7), ("Claude Sonnet 5.5, seed 102 + rule", "Claude", "default", 1455, 7)]

COLOR = {"Claude": "#f47230", "GPT": "#257de0", "Gemini": "#00b894", "DeepSeek": "#f2a600"}   # validated (dataviz)
MARKER = {"Claude": "o", "GPT": "s", "Gemini": "D", "DeepSeek": "^"}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True, layout="constrained")
panels = [("Image only (overnight, BroadBox)", IMAGE_ONLY, 20, 1475, "v1 reference route"),
          ("Heights given (overnight, BroadBox)", HEIGHTS_GIVEN, 20, 1475, "v1 reference route"),
          ("Nozzle camera (our trials, Day 2)", NOZZLE, 10, 1097, "reference route, mean of 20 decks")]
for ax, (title, rows, budget, ref, ref_label) in zip(axes, panels):
    ax.axhline(ref, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(budget * 1.02 if budget == 20 else 10.2, ref, f"{ref_label}: {ref:,} mm", color=MUTED, fontsize=8.5,
            ha="right", va="bottom")
    for name, fam, effort, d, e in rows:
        hollow = effort == "low"
        ax.scatter(e, d, s=70, marker=MARKER[fam], zorder=3, linewidths=1.8,
                   facecolors="white" if hollow else COLOR[fam], edgecolors=COLOR[fam] if hollow else "white")
    best = min(rows, key=lambda r: r[3])
    worst = max(rows, key=lambda r: r[3])
    def label(r):
        return f"{r[0]}{'' if r[2] in ('one', 'default') else ', ' + r[2] + ' effort'}: {r[3]:,} mm"
    ax.annotate(label(worst), (worst[4], worst[3]), xytext=(0, 12), textcoords="offset points", ha="left" if worst[4] < budget / 2 else "center",
                fontsize=8, color=INK)
    if budget == 20:     # best run: label in the empty space above the cluster, with a thin pointer
        ties = [r for r in rows if r[3] == best[3] and r is not best]
        tie = f" (tied: {ties[0][0]}, {ties[0][4]} exp.)" if ties else ""
        ax.annotate("Best: " + label(best) + tie, (best[4], best[3]), xytext=(budget * 0.98, 1105), ha="right", fontsize=8,
                    color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    else:
        ax.annotate("Best: " + label(best), (best[4], best[3]), xytext=(0, -16), textcoords="offset points",
                    ha="center", fontsize=8, color=INK)
    ax.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.set_xlim(0, budget + 1 if budget == 20 else 10.5)
    ax.set_xlabel("Experiments used" + (" (budget 20)" if budget == 20 else " (budget 10 credits)"))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
axes[0].set_ylabel("Nozzle travel of the handed-in protocol (mm)\nlower is better")
axes[0].set_ylim(900, 1550)
handles = [plt.Line2D([], [], marker=MARKER[f], ls="", color=COLOR[f], markersize=8, label=f) for f in COLOR]
handles += [plt.Line2D([], [], marker="o", ls="", markerfacecolor=MUTED, markeredgecolor=MUTED, markersize=8, label="maximum effort"),
            plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=MUTED, markersize=8, markeredgewidth=1.8, label="low effort")]
fig.legend(handles=handles, loc="outside upper center", ncol=6, frameon=False, fontsize=9)
fig.text(0.0, -0.06, "Every run shown handed in a protocol that finished all 7 steps with no crash (31 of 31). Overnight: one run "
         "per agent setup on version 1 of our sandbox; random answers score 100,000 mm. Nozzle camera: our own trials at default effort, each on "
         "its own hidden deck; the shown route also had to work on at least 12 of 16 hidden deck copies.",
         fontsize=8.5, color=MUTED, wrap=True)
fig.savefig(OUT.with_suffix(".png"), dpi=300, bbox_inches="tight")
fig.savefig(OUT.with_suffix(".pdf"), bbox_inches="tight")
print(OUT.with_suffix(".png"))
