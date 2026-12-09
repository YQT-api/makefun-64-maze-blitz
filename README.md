# makefun-64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/YQT-api/makefun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/YQT-api/makefun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fast exact shortest-path solver for batches of up to 64 grid mazes (each up to
120x120) in pure Python 3, standard library only. It prints, per maze, the
minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable.

The search is a hybrid BFS. Normally the whole frontier is one Python int
(one bit per cell), so each BFS level is a handful of C-implemented big-int
shifts and ANDs. In a long narrow corridor, where the frontier stays tiny for
thousands of levels, it hands over to a plain per-cell BFS instead.

## Run it

```sh
python3 main.py < sample.txt
```

Expected output:

```text
8
-1
```

It also reads `/input/*.in` and writes `/output/*.out` when that layout is
present. Run `python3 test_solver.py` for correctness checks against a naive
BFS and timing checks at the maximum size.

---

<sub>Entered on [make.fun](https://make.fun/?ref=2p34322t&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
