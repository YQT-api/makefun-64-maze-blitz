#!/usr/bin/env python3
"""Fast exact shortest-path solver for batches of grid mazes.

Entry for the make.fun "64-Maze Blitz" bounty.

Input (stdin):
    T
    R C
    <R rows of '.', '#', 'S', 'E'>
    ... repeated T times

Output:
    One line per maze: the minimum number of 4-directional steps
    from 'S' to 'E', or -1 if unreachable.

If /input contains *.in files (the layout named in the brief), each
file is solved as a batch and written to /output/<name>.out instead.
A file whose first line is "R C" is treated as a single maze.

Method: bit-parallel BFS. The whole frontier is one Python int
(one bit per cell), so each BFS level is a handful of C-implemented
big-int shifts/ANDs instead of a Python loop over every cell.
Rows are mirrored horizontally when packed (int(row, 2) puts the
first character in the highest bit); mirroring preserves adjacency
and therefore distances, and S/E are located in mirrored columns.

One exception: in a long narrow corridor the frontier stays tiny
for thousands of levels, and big-int ops on the full grid stop
paying off. If the frontier stays <= 16 cells for 24 straight
levels, the search hands over to a plain per-cell BFS (padded
bytearray, list as queue) starting from the current frontier.
"""

import os
import sys

# '.' / 'S' / 'E' -> '1' (free), everything else -> '0' (wall)
_TABLE = bytes(
    ord("1") if chr(i) in ".SE" else ord("0") for i in range(256)
)

# byte value -> its 8 bits as 0/1 bytes, least-significant bit first
_BIT_EXPAND = [bytes((b >> i) & 1 for i in range(8)) for b in range(256)]


def _finish_cell_bfs(free, visited, frontier, dist, target, r_count, c_count):
    """Continue BFS per-cell from a bit-parallel frontier at distance dist."""
    total = r_count * c_count
    blocked_bits = (visited | ~free) & ((1 << total) - 1)
    raw = blocked_bits.to_bytes((total + 7) // 8, "little")
    unpadded = b"".join(map(_BIT_EXPAND.__getitem__, raw))[:total]

    width = c_count + 2
    blocked = bytearray(b"\x01" * ((r_count + 2) * width))
    for r in range(r_count):
        dst = (r + 1) * width + 1
        blocked[dst : dst + c_count] = unpadded[r * c_count : (r + 1) * c_count]

    queue = []
    f = frontier
    while f:
        lsb = f & -f
        r, c = divmod(lsb.bit_length() - 1, c_count)
        queue.append((r + 1) * width + c + 1)
        f ^= lsb
    tr, tc = divmod(target, c_count)
    target_pos = (tr + 1) * width + tc + 1

    head = 0
    while head < len(queue):
        end = len(queue)
        dist += 1
        while head < end:
            p = queue[head]
            head += 1
            for nb in (p - 1, p + 1, p - width, p + width):
                if not blocked[nb]:
                    if nb == target_pos:
                        return dist
                    blocked[nb] = 1
                    queue.append(nb)
    return -1


def solve_one(rows, r_count, c_count):
    """rows: list of bytes, each of length c_count. Returns int distance."""
    free = 0
    start = target = -1
    for r, row in enumerate(rows):
        s = row.find(b"S")
        if s != -1:
            start = r * c_count + (c_count - 1 - s)
        e = row.find(b"E")
        if e != -1:
            target = r * c_count + (c_count - 1 - e)
        free |= int(row.translate(_TABLE), 2) << (r * c_count)

    if start == -1 or target == -1:
        return -1
    if start == target:
        return 0

    total = r_count * c_count
    all_cells = (1 << total) - 1
    first_col = 0
    last_col = 0
    for r in range(r_count):
        first_col |= 1 << (r * c_count)
        last_col |= 1 << (r * c_count + c_count - 1)
    not_first = all_cells ^ first_col
    not_last = all_cells ^ last_col

    frontier = 1 << start
    target_bit = 1 << target
    visited = frontier
    dist = 0
    width = c_count
    small_streak = 0
    while frontier:
        frontier = (
            ((frontier & not_last) << 1)
            | ((frontier & not_first) >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & free & ~visited
        dist += 1
        if frontier & target_bit:
            return dist
        visited |= frontier
        if frontier and frontier.bit_count() <= 16:
            small_streak += 1
            if small_streak >= 24:
                return _finish_cell_bfs(
                    free, visited, frontier, dist, target, r_count, c_count
                )
        else:
            small_streak = 0
    return -1


def solve_batch(data):
    """Parse a batch (or a single maze) from bytes, return list of answers."""
    lines = [ln.strip() for ln in data.splitlines()]
    lines = [ln for ln in lines if ln]
    if not lines:
        return []

    first = lines[0].split()
    idx = 1
    if len(first) == 1:
        count = int(first[0])
    elif len(first) == 2:
        # Single maze without a leading T: rewind so the loop reads R C.
        count = 1
        idx = 0
    else:
        raise ValueError(f"unrecognised first line: {lines[0]!r}")

    answers = []
    for _ in range(count):
        r_count, c_count = (int(x) for x in lines[idx].split())
        idx += 1
        rows = []
        for _ in range(r_count):
            row = lines[idx].replace(b" ", b"")[:c_count].ljust(c_count, b"#")
            idx += 1
            rows.append(row)
        answers.append(solve_one(rows, r_count, c_count))
    return answers


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    answers = solve_batch(fh.read())
                out_name = name[:-3] + ".out"
                with open(os.path.join("/output", out_name), "w") as fh:
                    fh.write("\n".join(map(str, answers)) + "\n")
            return

    answers = solve_batch(sys.stdin.buffer.read())
    if answers:
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
