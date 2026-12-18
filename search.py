from dijkstra import Dijkstra, SearchResult, validate_graph
from landmarks import LandmarkedGraph, build_landmarked_graph
from landmark_astar import LandmarkAStar, landmark_heuristic


def dijkstra(graph, start, goal):
    return Dijkstra(graph).solve(start, goal)


def landmark_distances(graph, landmarks):
    solver = Dijkstra(graph)
    return {node: solver.distances_from(node) for node in landmarks}


def astar(graph, start, goal, distances):
    return LandmarkAStar(LandmarkedGraph(graph, distances)).solve(start, goal)


def choose_landmarks(graph, k=4, strategy='spread', seed=0):
    return build_landmarked_graph(graph, k, strategy, seed).distances
