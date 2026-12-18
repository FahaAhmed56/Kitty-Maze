import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from search import MUD, WALL, random_maze, search  # noqa: E402

OPEN = [[0] * 5 for _ in range(5)]


def test_straight_line_on_empty_grid():
    for algo in ("bfs", "dijkstra", "greedy", "astar"):
        r = search(OPEN, (0, 0), (4, 0), algo)
        assert r.cost == 4 and r.path[0] == (0, 0) and r.path[-1] == (4, 0)


def test_unreachable_fish():
    g = [[0, WALL, 0], [0, WALL, 0], [0, WALL, 0]]
    assert search(g, (0, 0), (2, 0), "astar").path is None


def test_dijkstra_and_astar_walk_around_mud_but_bfs_goes_through():
    g = [[0, 0, 0, 0],
         [0, MUD, MUD, 0]]
    s, t = (0, 1), (3, 1)            # straight through mud: 3 + 3 + 1 = 7; around via the top row: 5
    assert search(g, s, t, "bfs").cost == 7
    assert search(g, s, t, "dijkstra").cost == 5
    assert search(g, s, t, "astar").cost == 5


def test_astar_is_optimal_and_explores_less_than_dijkstra():
    fewer = solved = 0
    for seed in range(50):
        grid, s, t = random_maze(seed=seed)
        d, a = search(grid, s, t, "dijkstra"), search(grid, s, t, "astar")
        if d.path is None:
            continue
        solved += 1
        assert abs(a.cost - d.cost) < 1e-9
        fewer += a.expanded <= d.expanded
    assert solved > 20 and fewer == solved


def test_weighted_astar_never_cheaper_than_optimal():
    for seed in range(30):
        grid, s, t = random_maze(seed=seed)
        d = search(grid, s, t, "dijkstra")
        if d.path:
            assert search(grid, s, t, "astar", 3.0).cost >= d.cost
