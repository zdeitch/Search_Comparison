"""Check shortest paths on saved CSVs, without downloading or plotting."""
import argparse
import csv
import math
from pathlib import Path
import random
from statistics import mean

import networkx as nx

from search import astar, choose_landmarks, dijkstra, validate_graph


def load_csv_graph(data, town="carlisle"):
    graph = nx.Graph()
    with (data / f'{town}_nodes.csv').open() as stream:
        for row in csv.DictReader(stream):
            graph.add_node(int(row['node_id']))
    with (data / f'{town}_edges.csv').open() as stream:
        for row in csv.DictReader(stream):
            graph.add_edge(int(row['from_node']), int(row['to_node']),
                           length=float(row['length_m']))
    validate_graph(graph)
    return graph


def run(data, pairs=100, seed=0, town="carlisle"):
    graph = load_csv_graph(data, town)
    tables = {strategy: choose_landmarks(graph, strategy=strategy, seed=seed)
              for strategy in ('random', 'spread')}
    rng = random.Random(seed)
    expanded = {name: [] for name in ('dijkstra', 'random', 'spread')}
    for _ in range(pairs):
        start, goal = rng.sample(list(graph), 2)
        expected = nx.dijkstra_path_length(graph, start, goal, weight='length')
        results = {'dijkstra': dijkstra(graph, start, goal)}
        results.update({name: astar(graph, start, goal, table)
                        for name, table in tables.items()})
        for name, result in results.items():
            assert result.path[0] == start and result.path[-1] == goal
            assert math.isclose(result.distance, expected, rel_tol=1e-10, abs_tol=1e-7)
            assert math.isclose(nx.path_weight(graph, result.path, 'length'),
                                expected, rel_tol=1e-10, abs_tol=1e-7)
            expanded[name].append(result.expanded)
    print(f'Graph: {len(graph)} nodes, {graph.number_of_edges()} edges')
    print(f'Passed: {pairs} route pairs, seed={seed}; all three searches match NetworkX')
    print('Mean expanded nodes (goal excluded):')
    for name, values in expanded.items():
        print(f'  {name}: {mean(values):.2f}')
    for name, table in tables.items():
        print(f'{name} landmarks: {list(table)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path(__file__).parent / 'data')
    parser.add_argument('--town', default='carlisle')
    parser.add_argument('--pairs', type=int, default=100)
    parser.add_argument('--seed', type=int, default=0)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error('--pairs must be positive')
    run(args.data, args.pairs, args.seed, args.town)
