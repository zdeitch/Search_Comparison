"""Dijkstra and landmark A* for undirected graphs with positive lengths."""
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
import math

import networkx as nx


@dataclass
class SearchResult:
    path: list
    distance: float
    expanded: int


def validate_graph(graph):
    if graph.is_directed() or graph.is_multigraph():
        raise ValueError("Expected a simple undirected graph")
    if not graph or not nx.is_connected(graph):
        raise ValueError("Expected a nonempty connected graph")
    if any(not math.isfinite(d['length']) or d['length'] <= 0
           for _, _, d in graph.edges(data=True)):
        raise ValueError("Edge lengths must be finite and positive")


def _search(graph, start, goal, heuristic, *, trace=None):
    if start not in graph or (goal is not None and goal not in graph):
        raise nx.NodeNotFound("Start and goal must be in the graph")
    serial = count()
    frontier = [(heuristic(start), next(serial), 0.0, start)]
    distances = {start: 0.0}
    parents = {}
    expanded = 0
    while frontier:
        _, _, distance, node = heappop(frontier)
        if distance != distances[node]:
            continue  # Ignore an outdated heap entry.
        if node == goal:
            path = [node]
            while path[-1] != start:
                path.append(parents[path[-1]])
            return SearchResult(path[::-1], distance, expanded)
        if trace is not None:
            trace.append(node)
        expanded += 1  # Count nodes whose neighbors are examined; exclude goal.
        for neighbor, data in graph[node].items():
            candidate = distance + data['length']
            if candidate < distances.get(neighbor, math.inf):
                distances[neighbor] = candidate
                parents[neighbor] = node
                heappush(frontier, (candidate + heuristic(neighbor),
                                    next(serial), candidate, neighbor))
    if goal is None:  # Full single-source run for landmark preprocessing.
        return distances
    raise nx.NetworkXNoPath(f"No path between {start} and {goal}")



class Dijkstra:
    """Use a graph with positive edge lengths, unchanged between queries."""

    def __init__(self, graph):
        self.graph = graph

    def solve(self, start, goal):
        if goal is None:
            raise nx.NodeNotFound("Missing goal")
        return _search(self.graph, start, goal, lambda node: 0.0)

    def distances_from(self, start):
        """Continue until the queue empties, recording every reachable distance."""
        return _search(self.graph, start, None, lambda node: 0.0)
