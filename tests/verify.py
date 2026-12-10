#!/usr/bin/env python3
"""Differential and maximum-size performance verification for main.py."""
import heapq
import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parent / "u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-kit"
PYTHON = sys.executable


def serialize(n, edges, queries):
    rows = [f"{n} {len(edges)} {len(queries)}"]
    rows.extend(f"{u} {v} {w}" for u, v, w in edges)
    rows.extend(f"{s} {t}" for s, t in queries)
    return ("\n".join(rows) + "\n").encode()


def reference(n, edges, queries):
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
    groups = {}
    answers = [None] * len(queries)
    for i, (s, t) in enumerate(queries):
        if s == t:
            answers[i] = 0
        else:
            groups.setdefault(s, set()).add(t)
    for source, targets in groups.items():
        dist = [None] * n
        dist[source] = 0
        heap = [(0, source)]
        left = len(targets)
        while heap and left:
            d, u = heapq.heappop(heap)
            if dist[u] != d:
                continue
            if u in targets:
                targets.remove(u)
                left -= 1
            for v, w in graph[u]:
                nd = d + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        for i, (s, t) in enumerate(queries):
            if s == source:
                answers[i] = dist[t] if dist[t] is not None else -1
    return answers


def invoke(data, case_id):
    with tempfile.TemporaryDirectory(prefix="spb-") as td:
        base = Path(td)
        (base / "input").mkdir()
        (base / "output").mkdir()
        (base / "input" / f"{case_id}.in").write_bytes(data)
        source = (ROOT / "main.py").read_text()
        source = source.replace('input_dir = "/input"', f'input_dir = {str(base / "input")!r}')
        source = source.replace('output_dir = "/output"', f'output_dir = {str(base / "output")!r}')
        runner = base / "main.py"
        runner.write_text(source)
        start = time.perf_counter()
        proc = subprocess.run([PYTHON, str(runner)], cwd=base, capture_output=True)
        elapsed = time.perf_counter() - start
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode(errors="replace"))
        output = base / "output" / f"{case_id}.out"
        if not output.exists():
            raise RuntimeError("solver did not create the expected output file")
        return output.read_bytes(), elapsed


def run_public():
    results = {}
    for path in sorted((KIT / "examples/input").glob("*.in")):
        data = path.read_bytes()
        got, elapsed = invoke(data, path.stem)
        expected = (KIT / "examples/reference" / f"{path.stem}.out").read_bytes()
        passed = got.splitlines() == expected.splitlines()
        results[path.stem] = {"passed": passed, "seconds": round(elapsed, 6),
                              "output_lines": len(got.splitlines())}
        if not passed:
            raise AssertionError(f"public example failed: {path.stem}")
    return results


def deterministic_diff():
    fixtures = [
        (1, [], [(0, 0), (0, 0)]),
        (4, [], [(0, 0), (0, 1), (2, 3)]),
        (5, [(0, 0, 0), (0, 1, 9), (0, 1, 2), (1, 2, 0), (2, 1, 0),
             (2, 3, 10**12), (0, 3, 10**12 + 2), (4, 4, 0)],
         [(0, 0), (0, 1), (0, 2), (0, 3), (3, 0), (4, 4), (0, 3)]),
        (6, [(5, 4, 10**12), (4, 3, 10**12), (3, 2, 10**12),
             (2, 1, 10**12), (1, 0, 10**12)],
         [(5, 0), (5, 1), (0, 5), (3, 3)]),
        (4, [(0, 1, 0), (1, 2, 0), (2, 0, 0), (2, 3, 7),
             (0, 3, 20), (0, 1, 4)], [(0, 3), (1, 0), (3, 3)]),
    ]
    for case, (n, edges, queries) in enumerate(fixtures):
        got, _ = invoke(serialize(n, edges, queries), f"fixed{case}")
        actual = [int(x) for x in got.splitlines()]
        if actual != reference(n, edges, queries):
            raise AssertionError(f"deterministic differential failure on case {case}")
    return len(fixtures)


def random_diff(count=400):
    rng = random.Random(923817)
    for case in range(count):
        n = rng.randint(1, 24)
        m = rng.randint(0, min(80, n * n + 10))
        edges = [(rng.randrange(n), rng.randrange(n), rng.choice(
            [0, 0, 1, 2, 17, 10**9, 10**12])) for _ in range(m)]
        if case % 9 == 0 and n > 1:
            edges.extend((i, i + 1, 10**12) for i in range(n - 1))
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(1, 60))]
        if case % 7 == 0:
            queries.extend(queries[:4])
        data = serialize(n, edges, queries)
        got, _ = invoke(data, f"d{case}")
        actual = [int(x) for x in got.splitlines()]
        expected = reference(n, edges, queries)
        if actual != expected:
            raise AssertionError(f"differential failure on case {case}")
    return count


def speed_cases():
    rng = random.Random(20261210)
    cases = {}
    n, m = 15000, 30000
    edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(10**9 + 1)) for _ in range(m)]
    cases["random_sparse"] = (n, edges, [(0, rng.randrange(n)) for _ in range(7500)] +
                                [(1, rng.randrange(n)) for _ in range(7500)])
    n = 20000
    edges = [(i, i + 1, rng.randrange(10**11, 10**12 + 1)) for i in range(n - 1)]
    edges += [(i, i + 1000, 10**12) for i in range(0, n - 1000, 1000)]
    edges += [(i, i - 1, 10**12) for i in range(1, n)]
    cases["long_chain"] = (n, edges, [(s, rng.randrange(n)) for s in (0, 2, 5) for _ in range(3333)] + [(0, 0)])
    n = 21003
    edges = [(0, i, 1 + i % 19) for i in range(1, 15001)]
    edges += [(i, 15001 + (i % 6000), 2) for i in range(1, 15001)]
    edges += [(15001 + i, 21001, 3) for i in range(6000)]
    edges += [(21001, 15001 + i, 4) for i in range(6000)]
    edges += [(21001, 21002, 100)]
    edges += [(i, 1 + ((i + 1) % 15000), 7) for i in range(1, 10120)]
    assert len(edges) == 52120
    fan_queries = [(0, 15001 + i % 6000) for i in range(5001)]
    fan_queries += [(1, 15001 + i % 6000) for i in range(5000)]
    cases["wide_fanout"] = (n, edges, fan_queries)
    n, m = 7500, 17500
    edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(1000)) for _ in range(m)]
    pairs = [(rng.randrange(6), rng.randrange(n)) for _ in range(25)]
    cases["repeated_pairs"] = (n, edges, [pairs[i % 25] for i in range(50000)])
    n = 12345
    edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(3)) for _ in range(35249)]
    cases["many_ties"] = (n, edges, [(s, rng.randrange(n)) for s in range(3) for _ in range(3333)] + [(0, 0)])
    width = 110
    n = width * width
    edges = []
    for y in range(width):
        for x in range(width):
            u = y * width + x
            if x + 1 < width:
                edges.append((u, u + 1, rng.randrange(1, 1001)))
            if y + 1 < width:
                edges.append((u, u + width, rng.randrange(1, 1001)))
            if x:
                edges.append((u, u - 1, rng.randrange(1, 1001)))

    edges.extend((rng.randrange(n), rng.randrange(n), rng.randrange(1, 27693)) for _ in range(20))
    edges.extend((rng.randrange(n), rng.randrange(n), rng.randrange(1, 1001)) for _ in range(4444))
    assert len(edges) == 40434
    cases["road_grid"] = (n, edges, [(s, rng.randrange(n)) for s in (0, n - 1, n // 2) for _ in range(3333)] + [(0, 0)])
    # One input has one graph. Disjoint blocks simulate the hidden pack's
    # 291 sources with component-local work and the same aggregate size.
    n = 17973
    offsets = []
    remaining = n
    base = 0
    for b in range(150):
        size = min(200, remaining - (149 - b) * 40)
        size = max(40, size)
        offsets.append((base, size))
        base += size
        remaining -= size
    edges = []
    for _ in range(33918):
        off, size = offsets[rng.randrange(len(offsets))]
        edges.append((off + rng.randrange(size), off + rng.randrange(size), rng.randrange(1001)))
    sources = []
    for b, (off, size) in enumerate(offsets):
        sources.append(off)
        if b < 141:
            sources.append(off + 1)
    assert len(sources) == 291
    source_block = {off: (off, size) for off, size in offsets}
    source_block.update({off + 1: (off, size) for off, size in offsets[:141]})
    queries = [(source, block[0] + rng.randrange(block[1]))
               for source in sources for block in [source_block[source]] for _ in range(3)]
    while len(queries) < 1054:
        source = sources[len(queries) % len(sources)]
        block = next((off, size) for off, size in offsets if off <= source < off + size)
        queries.append((source, block[0] + rng.randrange(block[1])))
    queries = queries[:1054]
    cases["many_sources"] = (n, edges, queries)
    out = {}
    for name, (n, edges, queries) in cases.items():
        data = serialize(n, edges, queries)
        actual_bytes, elapsed = invoke(data, name)
        actual = [int(value) for value in actual_bytes.splitlines()]
        expected = reference(n, edges, queries)
        if actual != expected:
            raise AssertionError(f"speed-stress correctness failure: {name}")
        out[name] = round(elapsed, 6)
    return out, sum(len(case[2]) for case in cases.values())


def main():
    public = run_public()
    fixed = deterministic_diff()
    random_count = random_diff()
    differential = fixed + random_count
    stress, stress_answers = speed_cases()
    results = {"python": sys.version, "public_examples": public,
               "differential": {"deterministic_cases": fixed, "random_cases": random_count,
                                "cases": differential, "passed": differential,
                                "pass_rate": "100%"},
               "speed_stress": {"cases": len(stress), "answers_checked": stress_answers,
                                "timings_seconds": stress}}
    (ROOT / "tests/results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
