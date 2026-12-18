import argparse
from itertools import islice
import csv
import math
import random
from pathlib import Path
from statistics import mean

import networkx as nx

from check_milestone import load_csv_graph
from dijkstra import Dijkstra
from landmarks import LandmarkedGraph, build_landmarked_graph
from landmark_astar import LandmarkAStar


def sample_routes(graph, size=500, seed=2026):
    nodes = list(graph)
    rng = random.Random(seed)
    width = len(nodes) - 1
    for index in rng.sample(range(len(nodes) * width), size):
        i, j = divmod(index, width)
        yield nodes[i], nodes[j + (j >= i)]


def generate_routes(graph, size=500, min_distance=500, seed=2026):
    nodes = list(graph)
    rng = random.Random(seed)

    routes = []
    seen = set()

    solver = Dijkstra(graph)

    possible = len(nodes) * (len(nodes) - 1)
    if not 0 <= size <= possible:
        raise ValueError("Invalid number of ordered pairs")
    while len(routes) < size:
        if len(seen) == possible:
            raise ValueError("Too few routes meet the minimum distance")
        start, goal = rng.sample(nodes, 2)

        if (start, goal) in seen:
            continue

        seen.add((start, goal))

        result = solver.solve(start, goal)

        if result.distance < min_distance:
            continue

        expected = nx.dijkstra_path_length(graph, start, goal, weight="length")
        checked(result, graph, start, goal, expected)
        info = (start, goal, result.distance, result.expanded)
        routes.append(info)

    return routes


def checked(result, graph, start, goal, expected):
    if (result.path[0] != start or result.path[-1] != goal or
            not all(math.isclose(value, expected, rel_tol=1e-10, abs_tol=1e-7)
                    for value in (result.distance,
                                  nx.path_weight(graph, result.path, 'length')))):
        raise ValueError((start, goal, result))
    return result.expanded


def run_pilot():
    graph = load_csv_graph(Path('data'))
    baseline = Dijkstra(graph)
    routes = []
    for start, goal in sample_routes(graph):
        length = nx.dijkstra_path_length(graph, start, goal, weight='length')
        count = checked(baseline.solve(start, goal), graph, start, goal, length)
        routes.append((start, goal, length, count))
    print('Dijkstra', mean(row[3] for row in routes))
    with open('routes.csv', 'w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['start', 'goal', 'meters', 'dijkstra'])
        writer.writerows(routes)
    with open('trials.csv', 'w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['k', 'seed', 'strategy', 'mean_expanded', 'landmarks'])
        for k in (2, 4, 8):
            for seed in range(20):
                for strategy in ('random', 'spread'):
                    network = build_landmarked_graph(graph, k, strategy, seed)
                    solver = LandmarkAStar(network)
                    counts = [checked(solver.solve(s, t), graph, s, t, d)
                              for s, t, d, _ in routes]
                    writer.writerow([k, seed, strategy, mean(counts),
                                     ' '.join(map(str, network.distances))])


COUNTS = (1, 2, 4, 8, 16, 32)
TOWNS = ("carlisle", "gettysburg", "harrisburg")


def run_town(town, output):
    graph = load_csv_graph(Path("data"), town)
    routes = generate_routes(graph)
    folder = output / town
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "routes.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["start", "goal", "meters", "dijkstra"])
        writer.writerows(routes)
    print(town, "baseline", mean(row[3] for row in routes), flush=True)

    with (folder / "trials.csv").open("w", newline="") as trials, (
            folder / "queries.csv").open("w", newline="") as queries:
        summary = csv.writer(trials)
        detail = csv.writer(queries)
        summary.writerow(["k", "seed", "strategy", "mean_expanded", "landmarks"])
        detail.writerow(["k", "seed", "strategy", "start", "goal", "expanded"])
        for seed in range(20):
            # Use prefixes so doubling k retains all previously selected sites.
            control = None
            for strategy in ("random", "spread"):
                full = build_landmarked_graph(graph, max(COUNTS), strategy, seed)
                for k in COUNTS:
                    tables = dict(islice(full.distances.items(), k))
                    solver = LandmarkAStar(LandmarkedGraph(graph, tables))
                    counts = []
                    for start, goal, distance, _ in routes:
                        result = solver.solve(start, goal)
                        count = checked(result, graph, start, goal, distance)
                        counts.append(count)
                        detail.writerow([k, seed, strategy, start, goal, count])
                    if k == 1:
                        observed = (list(tables), counts)
                        if control is not None and control != observed:
                            raise ValueError("Single-landmark control failed")
                        control = observed
                    summary.writerow([k, seed, strategy, mean(counts),
                                      " ".join(map(str, tables))])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--town", choices=TOWNS)
    parser.add_argument("--pilot", action="store_true", help="Repeat the original Carlisle pilot")
    args = parser.parse_args()
    if args.pilot:
        run_pilot()
    else:
        for town in ([args.town] if args.town else TOWNS):
            run_town(town, Path("results"))
