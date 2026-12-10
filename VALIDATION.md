# Validation

All local timing numbers are wall-clock seconds measured on this workspace's Python 3.12.3 runtime. The competition uses Python 3.13; local measurements are comparative only and do not predict grader CPU time. Each public example was run as an independent process with file-based input/output. The local kit grader verified the kit inputs, but could not start its worker: it reported `git init: spawnSync git EPERM`. The host also mounts `/input` read-only, so the verification harness runs a temporary copy with the input/output directory constants redirected to temporary folders; the file format, solver logic, and expected output comparison are unchanged.

## Public examples

| Example | Result | Wall time (s) | Output lines |
| --- | --- | ---: | ---: |
| `ex1-brief` | PASS | 0.040833 | 2 |
| `ex2-edges` | PASS | 0.028488 | 43 |
| `ex3-single` | PASS | 0.030293 | 1 |
| `p1-practice` | PASS | 0.141533 | 10,000 |

## Differential correctness

`tests/verify.py` compared the solver to an independent textbook Dijkstra implementation on 405 cases: 5 fixed edge-case fixtures and 400 seeded random graphs. All 405 passed (100%). Cases include empty graphs, a single vertex, self-loops, parallel edges, zero-weight cycles, repeated queries, unreachable destinations, `s == t`, long chains, and weights through `10^12`.

## Maximum-size speed stress

Each generated graph was run in a fresh process and compared answer-for-answer with the independent reference: 7 graphs and 106,055 answers checked. Figures include Python startup and file I/O and are local wall-clock measurements.

| Stress case | Size / query pattern | Wall time (s) |
| --- | --- | ---: |
| Random sparse | 15,000 nodes, 30,000 edges, 15,000 queries, 2 sources | 0.109326 |
| Long chain | 20,000 nodes, 40,017 edges, 10,000 queries, 3 sources | 0.147396 |
| Wide fan-out | 21,003 nodes, 52,120 edges, 10,001 queries, 2 sources | 0.116197 |
| Repeated pairs | 7,500 nodes, 17,500 edges, 50,000 queries over 25 pairs | 0.128931 |
| Many ties | 12,345 nodes, 35,249 edges, 10,000 queries, weights 0–2 | 0.175376 |
| Road grid | 12,100 nodes, 40,434 edges, 10,000 queries, 3 sources | 0.164193 |
| Many sources | 17,973 nodes, 33,918 edges, 1,054 queries over 291 sources | 0.081339 |

All measured runs were below half the corresponding stated cap. The generated stress data is not stored in the repository; only the generator and aggregate results are included.
