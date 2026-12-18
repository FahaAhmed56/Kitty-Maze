"""Grid path-finding: BFS, Dijkstra, Greedy best-first and (weighted) A*.

The grid has walls (#) and, optionally, "mud" cells that cost 3 to walk through
instead of 1, which is what separates BFS (counts steps) from Dijkstra / A* (count cost).

All four share one priority-queue loop; only the priority differs:

    BFS        priority = order discovered        (ignores cost)
    Dijkstra   priority = g                        (cost so far)
    Greedy     priority = h                        (guess of cost to go)
    A*         priority = g + w·h                  (w = 1 is optimal; w > 1 = "weighted A*")

h = Manhattan distance to the fish — never more than the true cost, so A* (w = 1) is optimal.
Ties are broken by smaller h, then by insertion order — web/index.html uses the exact same rule.
"""
from __future__ import annotations

import heapq
import random
from dataclasses import dataclass

MOVES = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # up, right, down, left
WALL, FREE, MUD = 1, 0, 2
COST = {FREE: 1, MUD: 3}


@dataclass
class Result:
    path: list | None
    cost: float
    expanded: int
    order: list           # cells in the order they were expanded (for the animation)


def h(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def search(grid, start, goal, algo: str = "astar", weight: float = 1.0) -> Result:
    H, W = len(grid), len(grid[0])
    g = {start: 0.0}
    parent = {start: None}
    counter = 0
    open_ = [(0.0, h(start, goal), counter, start)]
    closed, order = set(), []
    while open_:
        _, _, _, cur = heapq.heappop(open_)
        if cur in closed:
            continue
        closed.add(cur)
        order.append(cur)
        if cur == goal:
            path = []
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            return Result(path[::-1], g[goal], len(order), order)
        x, y = cur
        for dx, dy in MOVES:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or grid[ny][nx] == WALL or (nx, ny) in closed:
                continue
            ng = g[cur] + COST[grid[ny][nx]]
            if algo == "bfs":
                if (nx, ny) in g:            # BFS: first discovery wins
                    continue
            elif ng >= g.get((nx, ny), float("inf")):
                continue
            g[(nx, ny)] = ng
            parent[(nx, ny)] = cur
            hh = h((nx, ny), goal)
            counter += 1
            pri = {"bfs": counter, "dijkstra": ng, "greedy": hh, "astar": ng + weight * hh}[algo]
            heapq.heappush(open_, (pri, hh, counter, (nx, ny)))
    return Result(None, float("inf"), len(order), order)


def random_maze(w=25, h_=25, walls=0.28, mud=0.10, seed=0):
    rng = random.Random(seed)
    grid = [[WALL if rng.random() < walls else (MUD if rng.random() < mud else FREE) for _ in range(w)] for _ in range(h_)]
    start, goal = (1, h_ - 2), (w - 2, 1)
    for x, y in (start, goal):
        grid[y][x] = FREE
    return grid, start, goal
