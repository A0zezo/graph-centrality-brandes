"""Brandes' algorithm for betweenness centrality, plus closeness and degree.

Betweenness counts, for every pair of nodes, how many of the shortest paths between them pass
through each node. The obvious way to compute it runs a shortest-path search per pair; Brandes does
one per source by accumulating dependencies backwards along the BFS layers.
"""
from __future__ import annotations

from collections import deque


def _as_adjacency(graph):
    if not isinstance(graph, dict):
        raise TypeError("graph must be a dict of node -> neighbours")
    for node, neighbours in graph.items():
        for neighbour in neighbours:
            if neighbour not in graph:
                raise KeyError(f"edge points at unknown node {neighbour!r}")
    return graph


def betweenness(graph, normalized: bool = True, directed: bool = False):
    """Betweenness centrality per node. Undirected graphs are halved before normalising."""
    graph = _as_adjacency(graph)
    nodes = list(graph)
    centrality = {node: 0.0 for node in nodes}
    for source in nodes:
        stack = []
        predecessors = {node: [] for node in nodes}
        sigma = dict.fromkeys(nodes, 0.0)
        sigma[source] = 1.0
        distance = dict.fromkeys(nodes, -1)
        distance[source] = 0
        queue = deque([source])
        while queue:
            node = queue.popleft()
            stack.append(node)
            for neighbour in graph[node]:
                if distance[neighbour] < 0:
                    queue.append(neighbour)
                    distance[neighbour] = distance[node] + 1
                if distance[neighbour] == distance[node] + 1:
                    sigma[neighbour] += sigma[node]
                    predecessors[neighbour].append(node)
        delta = dict.fromkeys(nodes, 0.0)
        while stack:
            node = stack.pop()
            for predecessor in predecessors[node]:
                if sigma[node]:
                    delta[predecessor] += sigma[predecessor] / sigma[node] * (1.0 + delta[node])
            if node != source:
                centrality[node] += delta[node]
    if not directed:
        centrality = {node: value / 2.0 for node, value in centrality.items()}
    if normalized and len(nodes) > 2:
        scale = 1.0 / ((len(nodes) - 1) * (len(nodes) - 2))
        if directed:
            scale = 1.0 / ((len(nodes) - 1) * (len(nodes) - 2))
        else:
            scale = 2.0 / ((len(nodes) - 1) * (len(nodes) - 2))
        centrality = {node: value * scale for node, value in centrality.items()}
    return centrality


def closeness(graph, directed: bool = False):
    """Inverse of the average shortest-path distance to every reachable node."""
    graph = _as_adjacency(graph)
    nodes = list(graph)
    scores = {}
    for source in nodes:
        distance = {source: 0}
        queue = deque([source])
        while queue:
            node = queue.popleft()
            for neighbour in graph[node]:
                if neighbour not in distance:
                    distance[neighbour] = distance[node] + 1
                    queue.append(neighbour)
        reachable = len(distance) - 1
        if reachable == 0:
            scores[source] = 0.0
            continue
        total = sum(distance.values())
        scores[source] = reachable / total
    return scores


def degree(graph):
    """Degree per node, counting each edge once on an undirected graph."""
    graph = _as_adjacency(graph)
    return {node: len(set(neighbours)) for node, neighbours in graph.items()}
