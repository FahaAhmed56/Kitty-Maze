"""Benchmark the four searches on 500 random mazes, sweep the A* weight, draw charts.

    python benchmark.py   →  outputs/*.png  +  outputs/metrics.json
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

from search import MUD, WALL, random_maze, search  # noqa: E402

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
BG, INK, MUTED = "#fbf7ff", "#362f47", "#9890aa"
COL = {"bfs": "#7cc6fe", "dijkstra": "#b69cff", "greedy": "#ff9f43", "astar": "#ff6fa0"}
NAME = {"bfs": "BFS", "dijkstra": "Dijkstra", "greedy": "Greedy", "astar": "A*"}
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": "white", "axes.edgecolor": "#e9e1f3",
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
                     "axes.grid": True, "grid.color": "#f3eef9", "axes.titleweight": "bold",
                     "legend.frameon": False, "savefig.dpi": 160, "savefig.facecolor": BG})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)
    print("  wrote", OUT / name)


# --- 1. head-to-head on 500 solvable mazes -------------------------------------------
algos = ["bfs", "dijkstra", "greedy", "astar"]
rows, seed, skipped = [], 0, 0
while len(rows) < 500:
    grid, s, g = random_maze(seed=seed)
    seed += 1
    res = {a: search(grid, s, g, a) for a in algos}
    if res["dijkstra"].path is None:
        skipped += 1
        continue
    best = res["dijkstra"].cost
    rows.append({a: (res[a].expanded, res[a].cost / best) for a in algos})
summary = {}
for a in algos:
    exp = np.array([r[a][0] for r in rows])
    ratio = np.array([r[a][1] for r in rows])
    summary[a] = {"expanded_mean": float(exp.mean()), "expanded_median": float(np.median(exp)),
                  "cost_ratio_mean": float(ratio.mean()), "optimal_share": float(np.mean(ratio < 1 + 1e-9)),
                  "worst_ratio": float(ratio.max())}
    print(f"  {NAME[a]:9s} expands {exp.mean():6.1f} cells · optimal {np.mean(ratio < 1 + 1e-9):5.1%} · "
          f"avg cost +{(ratio.mean() - 1) * 100:4.1f}% · worst +{(ratio.max() - 1) * 100:.0f}%")

# --- 2. weighted A* sweep --------------------------------------------------------------
weights = [1.0, 1.2, 1.5, 2.0, 3.0, 5.0]
sweep = {}
for w in weights:
    exp, ratio = [], []
    sd = 0
    while len(exp) < 300:
        grid, s, g = random_maze(seed=10_000 + sd)
        sd += 1
        opt = search(grid, s, g, "dijkstra")
        if opt.path is None:
            continue
        r = search(grid, s, g, "astar", w)
        exp.append(r.expanded)
        ratio.append(r.cost / opt.cost)
    sweep[w] = {"expanded": float(np.mean(exp)), "cost_ratio": float(np.mean(ratio)), "optimal_share": float(np.mean(np.array(ratio) < 1 + 1e-9))}
    print(f"  A* w={w}: expands {np.mean(exp):.1f} · cost +{(np.mean(ratio) - 1) * 100:.1f}% · optimal {sweep[w]['optimal_share']:.0%}")

(OUT / "metrics.json").write_text(json.dumps({"mazes": len(rows), "unsolvable_skipped": skipped, "grid": "25x25, 28% walls, 10% mud (cost 3)",
                                              "algorithms": summary, "weighted_astar": {str(k): v for k, v in sweep.items()}}, indent=2))

# --- charts --------------------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.4))
names = [NAME[a] for a in algos]
vals = [summary[a]["expanded_mean"] for a in algos]
bars = a1.bar(names, vals, color=[COL[a] for a in algos])
for b, v in zip(bars, vals):
    a1.text(b.get_x() + b.get_width() / 2, v + 4, f"{v:.0f}", ha="center", weight="bold")
a1.set_ylabel("cells explored (mean of 500 mazes)"); a1.set_title("How much searching each one does")
opt = [summary[a]["optimal_share"] * 100 for a in algos]
bars = a2.bar(names, opt, color=[COL[a] for a in algos])
for b, v, a in zip(bars, opt, algos):
    a2.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.0f}%\n(+{(summary[a]['cost_ratio_mean'] - 1) * 100:.1f}% cost)", ha="center", fontsize=9, weight="bold")
a2.set_ylim(0, 125); a2.set_ylabel("% of mazes with the cheapest path"); a2.set_title("Does it find the cheapest path? (mud costs 3)")
save(fig, "01_algorithms.png")

fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.plot([sweep[w]["expanded"] for w in weights], [(sweep[w]["cost_ratio"] - 1) * 100 for w in weights], "-o", color=COL["astar"], lw=2.4, ms=8)
for w in weights:
    ax.annotate(f"w={w}", (sweep[w]["expanded"], (sweep[w]["cost_ratio"] - 1) * 100), textcoords="offset points", xytext=(8, 6), fontsize=9)
ax.set_xlabel("cells explored (less = faster)"); ax.set_ylabel("extra path cost vs. optimal (%)")
ax.set_title("Weighted A*: trading path quality for speed")
save(fig, "02_weighted_astar.png")

grid, s, g = random_maze(seed=7)
fig, axes = plt.subplots(1, 4, figsize=(16, 4.6))
cmap = ListedColormap(["#ffffff", "#4a3f5e", "#d8c3a5"])
for ax, a in zip(axes, algos):
    r = search(grid, s, g, a)
    base = np.array([[1 if c == WALL else (2 if c == MUD else 0) for c in row] for row in grid])
    ax.imshow(base, cmap=cmap, vmin=0, vmax=2)
    ex = np.array(r.order)
    ax.scatter(ex[:, 0], ex[:, 1], s=26, color=COL[a], alpha=0.45, marker="s", lw=0)
    if r.path:
        p = np.array(r.path)
        ax.plot(p[:, 0], p[:, 1], color=INK, lw=2.6)
    ax.plot(*s, "o", ms=11, color="#ff6fa0", mec=INK, mew=1.5)     # kitty
    ax.plot(*g, "*", ms=17, color="#7cc6fe", mec=INK, mew=1.2)     # fish
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_title(f"{NAME[a]}: {r.expanded} explored, cost {r.cost:.0f}")
fig.suptitle("Same maze, four searches — ● kitty, ★ fish, tinted squares explored, tan squares are mud (cost 3)", weight="bold")
save(fig, "03_same_maze.png")
