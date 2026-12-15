import itertools
import random
from collections import deque

import pytest

from centrality import betweenness, closeness, degree


def path_graph(n):
    return {i: [j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)}


def star_graph(n):
    graph = {0: list(range(1, n))}
    for i in range(1, n):
        graph[i] = [0]
    return graph


def brute_betweenness(graph, directed=False):
    """Count, for every pair, the share of shortest paths through each node."""
    nodes = list(graph)
    scores = {node: 0.0 for node in nodes}
    for source in nodes:
        for target in nodes:
            if source == target:
                continue
            # BFS counting all shortest paths
            distance = {source: 0}
            paths = {source: 1}
            queue = deque([source])
            order = [source]
            while queue:
                node = queue.popleft()
                for neighbour in graph[node]:
                    if neighbour not in distance:
                        distance[neighbour] = distance[node] + 1
                        paths[neighbour] = paths[node]
                        queue.append(neighbour)
                        order.append(neighbour)
                    elif distance[neighbour] == distance[node] + 1:
                        paths[neighbour] += paths[node]
            if target not in distance:
                continue
            # walk back from the target along shortest paths
            through = {node: 0.0 for node in nodes}
            stack = [target]
            through[target] = 1.0
            while stack:
                node = stack.pop()
                for neighbour in graph[node]:
                    if distance.get(neighbour) == distance[node] - 1:
                        through[neighbour] += through[node] * paths[neighbour] / paths[node]
                        stack.append(neighbour)
            for node in nodes:
                if node not in (source, target):
                    scores[node] += through.get(node, 0.0) / paths[target]
    if not directed:
        scores = {node: value / 2.0 for node, value in scores.items()}
    return scores


def test_path_graph_centre_is_the_most_central():
    graph = path_graph(5)
    scores = betweenness(graph, normalized=False)
    assert scores[2] == pytest.approx(4.0)
    assert scores[1] == pytest.approx(3.0)
    assert scores[0] == pytest.approx(0.0)


def test_star_centre_dominates():
    scores = betweenness(star_graph(6), normalized=False)
    assert scores[0] == pytest.approx(10.0)      # C(5, 2) pairs
    assert all(scores[i] == 0.0 for i in range(1, 6))


def test_triangle_is_symmetric():
    graph = {0: [1, 2], 1: [0, 2], 2: [0, 1]}
    scores = betweenness(graph)
    assert scores[0] == pytest.approx(scores[1]) == pytest.approx(scores[2])


def test_normalisation_bounds_the_scores():
    graph = path_graph(6)
    raw = betweenness(graph, normalized=False)
    norm = betweenness(graph, normalized=True)
    assert max(norm.values()) <= 1.0
    assert norm[2] == pytest.approx(raw[2] * 2.0 / (5 * 4))


def test_matches_brute_force_on_random_graphs():
    rng = random.Random(0)
    for _ in range(5):
        n = rng.randint(4, 7)
        graph = {i: [] for i in range(n)}
        for a, b in itertools.combinations(range(n), 2):
            if rng.random() < 0.4:
                graph[a].append(b)
                graph[b].append(a)
        fast = betweenness(graph, normalized=False)
        slow = brute_betweenness(graph)
        for node in graph:
            assert fast[node] == pytest.approx(slow[node], abs=1e-9), (node, graph)


def test_closeness_and_degree():
    graph = star_graph(5)
    close = closeness(graph)
    assert close[0] > close[1]
    assert degree(graph)[0] == 4
    assert degree(graph)[1] == 1


def test_validation():
    with pytest.raises(TypeError):
        betweenness([1, 2, 3])
    with pytest.raises(KeyError):
        betweenness({0: [5]})
