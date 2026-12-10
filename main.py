#!/usr/bin/env python3
"""Exact multi-query shortest paths for the make.fun program/v1 harness."""
import heapq
import os

INF = 10**18


def solve(input_path, output_path):
    with open(input_path, "rb") as stream:
        values = list(map(int, stream.read().split()))
    if not values:
        return
    n, m, q = values[0], values[1], values[2]
    pos = 3
    graph = [[] for _ in range(n)] if m else None
    for _ in range(m):
        u, v, w = values[pos], values[pos + 1], values[pos + 2]
        pos += 3
        if u != v:
            graph[u].append((v, w))

    answers = [-1] * q
    groups = {}
    for i in range(q):
        s, t = values[pos], values[pos + 1]
        pos += 2
        if s == t:
            answers[i] = 0
        elif m:
            groups.setdefault(s, {}).setdefault(t, []).append(i)
    heappush = heapq.heappush
    heappop = heapq.heappop
    for source, targets in groups.items():
        remaining = len(targets)
        distance = [INF] * n
        distance[source] = 0
        heap = [(0, source)]
        while heap and remaining:
            current, u = heappop(heap)
            if current != distance[u]:
                continue
            indices = targets.pop(u, None)
            if indices is not None:
                for index in indices:
                    answers[index] = current
                remaining -= 1
                if not remaining:
                    break
            for v, weight in graph[u]:
                candidate = current + weight
                if candidate < distance[v]:
                    distance[v] = candidate
                    heappush(heap, (candidate, v))
    with open(output_path, "wb") as stream:
        stream.write("\n".join(map(str, answers)).encode())
        stream.write(b"\n")


def main():
    input_dir = "/input"
    output_dir = "/output"
    names = os.listdir(input_dir)
    if len(names) != 1:
        raise RuntimeError("expected exactly one input file")
    name = names[0]
    if not name.endswith(".in"):
        raise RuntimeError("input file must use .in suffix")
    os.makedirs(output_dir, exist_ok=True)
    solve(os.path.join(input_dir, name), os.path.join(output_dir, name[:-3] + ".out"))


if __name__ == "__main__":
    main()
