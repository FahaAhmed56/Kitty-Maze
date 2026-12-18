# Kitty Maze 🐱🐟 — watch AI search find the fish

Draw walls and mud, then watch four classic AI search algorithms help a hungry kitten find its fish, exploring one square at a time. Then press **🏁 Race all 4** to compare them on the same maze. It's the same family of algorithms behind game characters, robot navigation and GPS route-finding, written from scratch.

![GUI](outputs/04_gui_race.png)

## Play

Open **`web/index.html`** in any browser. There's no server and nothing to install.
* **🧱 Wall / 🟫 Mud / 🧽 Erase:** click or drag on the grid. Mud is walkable but costs 3 instead of 1.
* **🐱 / 🐟:** move the kitty or the fish.
* **▶ Find the fish!** animates one search. **🏁 Race all 4** runs them back to back and fills the results table.
* **A\* weight:** above 1 makes A\* faster but no longer guarantees the cheapest path.

Re-run the benchmark:

```bash
pip install -r requirements.txt
python benchmark.py    # ~5 s → outputs/*.png, outputs/metrics.json
pytest -q              # 5 tests
```

## How it works

All four searches share one loop. They keep a priority queue of squares to visit next and always expand the most promising one. **Only the definition of "most promising" changes:**

| Search | Picks next the square with the lowest… | Cheapest path? |
|---|---|---|
| **BFS** | discovery order (it ignores costs, so it counts steps) | only if every square costs the same |
| **Dijkstra** | **g** = cost from the kitty so far | ✅ always |
| **Greedy** | **h** = straight-line (Manhattan) distance to the fish | ❌ no guarantee |
| **A\*** | **g + h** | ✅ always, because h never overestimates |

Ties are broken by smaller *h*, then by order found. `search.py` (Python) and `web/index.html` (JavaScript) use exactly the same rule: they give **identical results on 40/40 test mazes** (cells explored and path cost, all four algorithms).

## Results

Search algorithms don't train, so there are no training curves. Instead, here's a **benchmark on 500 random 25×25 mazes** (28% walls, 10% mud, unsolvable mazes skipped):

![algorithms](outputs/01_algorithms.png)

| Search | Squares explored (mean) | Found the cheapest path | Average extra cost |
|---|---|---|---|
| BFS | 428 | 9% | +11% (walks through mud) |
| Dijkstra | 423 | **100%** | 0% |
| Greedy | **71** | 1% | +27% (worst case +92%) |
| **A\*** | **161** | **100%** | **0%** |

**A\* finds the cheapest path every time while exploring 62% fewer squares than Dijkstra.** That's the whole point of a good heuristic. Greedy is fastest, but gives up path quality. BFS isn't wrong; it just answers a different question ("fewest steps", not "least effort").

![weighted A*](outputs/02_weighted_astar.png)

**Weighted A\*** (priority = g + w·h) trades quality for speed. At w = 1.2 it explores 31% fewer squares for only +0.7% path cost. Above w = 2 it behaves almost like Greedy.

![same maze](outputs/03_same_maze.png)

## Bugs I caught while building (kept here because they're instructive)
* **The animation froze when the kitty started walking.** It moves in half-steps, and `path[0.5]` doesn't exist. The fix was rounding down to the current square.
* **My first browser-vs-Python check reported 13/40 matches.** The algorithms were fine: the check compared `44.0` (Python) to `44` (JavaScript) as text. Compared as numbers, it's 40/40.

## Limitations
* Movement is 4-directional only (no diagonals). With diagonals, the Manhattan heuristic would need to change.
* The mazes are random scatter, not corridor-style mazes. On real mazes with long dead ends, all methods explore more and the gaps between them change.

## Files

```
web/index.html   the app: maze editor, animated searches, race + results table
search.py        BFS / Dijkstra / Greedy / A* (with weight) on a grid with walls and mud
benchmark.py     500-maze comparison, weighted-A* sweep, charts
tests/           5 tests
```

MIT License — made with 💖
