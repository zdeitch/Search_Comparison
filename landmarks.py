from dataclasses import dataclass
import random

import networkx as nx

from dijkstra import Dijkstra, validate_graph


@dataclass(frozen=True)
class LandmarkedGraph:
    graph: nx.Graph
    distances: dict


def random_landmarks(solver: Dijkstra, k=4, seed=0):
    nodes = random.Random(seed).sample(list(solver.graph), k)
    return {node: solver.distances_from(node) for node in nodes}


def farthest_first(solver: Dijkstra, k=4, seed=0):
    nodes = list(solver.graph)
    first = random.Random(seed).choice(nodes)
    tables = {first: solver.distances_from(first)}
    while len(tables) < k:
        candidates = (node for node in nodes if node not in tables)
        farthest = max(candidates, key=lambda v: min(t[v] for t in tables.values()))
        tables[farthest] = solver.distances_from(farthest)
    return tables


def build_landmarked_graph(graph, k=4, strategy='spread', seed=0):
    validate_graph(graph)
    if not 1 <= k <= len(graph):
        raise ValueError('k must be between 1 and the number of nodes')
    placements = {'random': random_landmarks, 'spread': farthest_first}
    if strategy not in placements:
        raise ValueError("strategy must be 'random' or 'spread'")
    tables = placements[strategy](Dijkstra(graph), k, seed)
    return LandmarkedGraph(graph, tables)
