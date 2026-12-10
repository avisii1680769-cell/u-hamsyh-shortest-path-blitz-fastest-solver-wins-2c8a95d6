# Shortest Path Blitz

[![Competition](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/)
[![Rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/avisii1680769-cell/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/)
[![Reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/avisii1680769-cell/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/)

An exact shortest-path solver for directed graphs with non-negative integer edge weights. It groups queries by source, reuses each source's Dijkstra search, and stops after all requested targets are settled. The entry reads the single `.in` file in `/input` and writes the matching `.out` file in `/output`.

## Runtime

- Python 3.13, standard library only
- Input bounds: 25,000 nodes, 60,000 edges, 50,000 queries
- Exact integer distances; `-1` for unreachable targets

Run in the competition harness with:

```sh
python3 main.py
```

Verification details and local timings are in [VALIDATION.md](VALIDATION.md).
