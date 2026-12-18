"""A* queries reuse a preprocessed road network."""
from dijkstra import _search
from landmarks import LandmarkedGraph
import networkx as nx


def landmark_heuristic(distances, node, goal):
    """Triangle inequality lower bound; valid for undirected road graphs."""
    return max((abs(table[node] - table[goal])
                for table in distances.values()), default=0.0)


class LandmarkAStar:
    def __init__(self, network: LandmarkedGraph):
        self.network = network

    def heuristic(self, node, goal):
        return landmark_heuristic(self.network.distances, node, goal)

    def solve(self, start, goal):
        if goal is None:
            raise nx.NodeNotFound("Missing goal")
        return _search(self.network.graph, start, goal,
                       lambda node: self.heuristic(node, goal))
