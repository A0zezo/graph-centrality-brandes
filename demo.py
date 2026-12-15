"""Betweenness on graphs where the answer is known, then on a random one for speed."""
import random
import time
from collections import deque

from centrality import betweenness, closeness, degree


def path_graph(n):
    return {i: [j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)}


def star_graph(n):
    graph = {0: list(range(1, n))}
    for i in range(1, n):
        graph[i] = [0]
    return graph


def random_graph(n, p, seed=0):
    rng = random.Random(seed)
    graph = {i: [] for i in range(n)}
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < p:
                graph[a].append(b)
                graph[b].append(a)
    return graph


def bfs(graph, source):
    distance = {source: 0}
    paths = {source: 1}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for neighbour in graph[node]:
            if neighbour not in distance:
                distance[neighbour] = distance[node] + 1
                paths[neighbour] = paths[node]
                queue.append(neighbour)
            elif distance[neighbour] == distance[node] + 1:
                paths[neighbour] += paths[node]
    return distance, paths


def brute(graph):
    """Exact: for each pair, sigma_sv * sigma_vt / sigma_st summed over ordered pairs."""
    nodes = list(graph)
    scores = {node: 0.0 for node in nodes}
    for source in nodes:
        d_s, sigma_s = bfs(graph, source)
        for target in nodes:
            if target == source or target not in d_s:
                continue
            d_t, sigma_t = bfs(graph, target)
            total = sigma_s[target]
            for node in nodes:
                if node in (source, target):
                    continue
                if d_s.get(node, -1) + d_t.get(node, -1) == d_s[target]:
                    scores[node] += sigma_s[node] * sigma_t[node] / total
    return {node: value / 2 for node, value in scores.items()}


print("graphs with a known answer")
print(f"{'graph':<14}{'node':>6}{'betweenness':>13}{'closeness':>11}{'degree':>8}")
for name, graph in (("path of 5", path_graph(5)), ("star of 6", star_graph(6))):
    scores = betweenness(graph, normalized=False)
    close = closeness(graph)
    degrees = degree(graph)
    for node in sorted(graph)[:3]:
        print(f"{name:<14}{node:>6}{scores[node]:>13.1f}{close[node]:>11.3f}{degrees[node]:>8}")

print()
print("Brandes against brute-force path counting on random graphs")
print(f"{'nodes':>6}{'edges':>7}{'brandes ms':>12}{'brute ms':>10}{'max diff':>10}")
for n, p in ((8, 0.4), (12, 0.3), (16, 0.25)):
    graph = random_graph(n, p, seed=n)
    edges = sum(len(v) for v in graph.values()) // 2
    t0 = time.perf_counter()
    fast = betweenness(graph, normalized=False)
    fast_ms = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    slow = brute(graph)
    slow_ms = (time.perf_counter() - t0) * 1000
    diff = max(abs(fast[node] - slow[node]) for node in graph)
    print(f"{n:>6}{edges:>7}{fast_ms:>12.2f}{slow_ms:>10.1f}{diff:>10.1e}")

print()
print("a bigger random graph, where brute force is not worth running")
graph = random_graph(400, 0.02, seed=1)
t0 = time.perf_counter()
scores = betweenness(graph)
elapsed = (time.perf_counter() - t0) * 1000
top = sorted(scores.items(), key=lambda item: -item[1])[:5]
print(f"  400 nodes, {sum(len(v) for v in graph.values()) // 2} edges: {elapsed:.0f} ms")
print(f"  most central: {[(node, round(value, 3)) for node, value in top]}")
print(f"  least central: {[(node, round(value, 3)) for node, value in sorted(scores.items(), key=lambda item: item[1])[:3]]}")
