#!/usr/bin/env python3
"""Correctness (vs naive BFS) and speed checks for main.py. Local only."""

import random
import time
from collections import deque

from main import solve_batch, solve_one


def naive(rows, r_count, c_count):
    start = target = None
    for r, row in enumerate(rows):
        for c, ch in enumerate(row.decode()):
            if ch == "S":
                start = (r, c)
            elif ch == "E":
                target = (r, c)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == target:
            return dist[(r, c)]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < r_count
                and 0 <= nc < c_count
                and rows[nr][nc : nc + 1] != b"#"
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


def random_maze(rng, r_count, c_count, wall_p):
    grid = [
        ["#" if rng.random() < wall_p else "." for _ in range(c_count)]
        for _ in range(r_count)
    ]
    grid[0][0] = "S"
    grid[r_count - 1][c_count - 1] = "E"
    return ["".join(row).encode() for row in grid]


def main():
    # Official sample from the brief.
    with open("sample.txt", "rb") as fh:
        assert solve_batch(fh.read()) == [8, -1], "sample failed"
    print("sample: OK ([8, -1])")

    # Random mazes vs naive BFS, varied sizes and wall densities.
    rng = random.Random(20261210)
    cases = 0
    for _ in range(400):
        r_count = rng.randint(2, 30)
        c_count = rng.randint(2, 30)
        wall_p = rng.choice([0.0, 0.15, 0.3, 0.45])
        rows = random_maze(rng, r_count, c_count, wall_p)
        got = solve_one(rows, r_count, c_count)
        want = naive(rows, r_count, c_count)
        assert got == want, (r_count, c_count, wall_p, got, want)
        cases += 1
    print(f"random vs naive BFS: OK ({cases} cases)")

    # Long narrow corridor (serpentine): frontier stays tiny for
    # thousands of levels, exercising the per-cell hand-over.
    rows = []
    for r in range(120):
        if r % 2 == 0:
            rows.append(bytearray(b"." * 120))
        else:
            row = bytearray(b"#" * 120)
            row[119 if (r // 2) % 2 == 0 else 0] = ord(".")
            rows.append(row)
    rows[0][0] = ord("S")
    rows[118][0] = ord("E")
    snake = [bytes(row) for row in rows]
    assert solve_one(snake, 120, 120) == naive(snake, 120, 120) == 7258
    start_t = time.perf_counter()
    for _ in range(64):
        solve_one(snake, 120, 120)
    print(f"64 x 120x120 serpentine corridor: {time.perf_counter() - start_t:.3f}s")

    # Worst-case-ish speed: 64 mazes at the max size, 120x120.
    for label, wall_p in [("open", 0.0), ("30% walls", 0.3)]:
        mazes = [random_maze(rng, 120, 120, wall_p) for _ in range(64)]
        start_t = time.perf_counter()
        answers = [solve_one(m, 120, 120) for m in mazes]
        elapsed = time.perf_counter() - start_t
        print(
            f"64 x 120x120 {label}: {elapsed:.3f}s "
            f"(brief limit 0.75s), reachable {sum(a != -1 for a in answers)}/64"
        )


if __name__ == "__main__":
    main()
