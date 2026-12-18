import math
import unittest

import networkx as nx

from dijkstra import Dijkstra
from landmarks import build_landmarked_graph
from landmark_astar import LandmarkAStar
from search import astar, choose_landmarks, dijkstra, landmark_heuristic


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.graph = nx.Graph()
        self.graph.add_weighted_edges_from(
            [(0, 1, 9), (0, 2, 2), (2, 1, 1), (1, 3, 3),
             (2, 3, 8), (3, 4, 2), (2, 4, 20)], weight='length')

    def test_all_pairs_and_heuristic_bounds(self):
        for strategy in ('random', 'spread'):
            tables = choose_landmarks(self.graph, k=2, strategy=strategy)
            for goal in self.graph:
                exact = nx.single_source_dijkstra_path_length(
                    self.graph, goal, weight='length')
                for start in self.graph:
                    h = landmark_heuristic(tables, start, goal)
                    self.assertLessEqual(h, exact[start] + 1e-9)
                    for neighbor, edge in self.graph[start].items():
                        self.assertLessEqual(h, edge['length'] +
                            landmark_heuristic(tables, neighbor, goal) + 1e-9)
                    for result in (dijkstra(self.graph, start, goal),
                                   astar(self.graph, start, goal, tables)):
                        self.assertTrue(math.isclose(result.distance, exact[start], abs_tol=1e-9))
                        self.assertEqual(result.path[0], start)
                        self.assertEqual(result.path[-1], goal)
                        self.assertAlmostEqual(nx.path_weight(
                            self.graph, result.path, 'length'), exact[start])

    def test_landmark_tables_and_reuse(self):
        graph = nx.Graph()
        graph.add_weighted_edges_from(
            [('A', 'B', 2), ('B', 'C', 3), ('C', 'D', 1), ('D', 'E', 4)],
            weight='length')
        network = build_landmarked_graph(graph, k=4, seed=1)
        self.assertEqual(list(network.distances), list('BEDA'))
        for landmark, table in network.distances.items():
            self.assertEqual(table, nx.single_source_dijkstra_path_length(
                graph, landmark, weight='length'))
        solver = LandmarkAStar(network)
        for start, goal in [('A', 'E'), ('C', 'B')]:
            self.assertEqual(solver.solve(start, goal).distance,
                             Dijkstra(graph).solve(start, goal).distance)

    def test_single_node(self):
        graph = nx.empty_graph(1)
        tables = choose_landmarks(graph, k=1)
        result = astar(graph, 0, 0, tables)
        self.assertEqual((result.path, result.distance, result.expanded), ([0], 0, 0))

    def test_invalid_inputs_and_unreachable_goal(self):
        with self.assertRaises(ValueError):
            choose_landmarks(self.graph.to_directed(), k=2)
        with self.assertRaises(ValueError):
            choose_landmarks(self.graph, k=6)
        with self.assertRaises(nx.NodeNotFound):
            dijkstra(self.graph, -1, 0)
        self.graph.add_node(9)
        with self.assertRaises(nx.NetworkXNoPath):
            dijkstra(self.graph, 0, 9)
        with self.assertRaises(ValueError):
            choose_landmarks(self.graph)


if __name__ == '__main__':
    unittest.main()
