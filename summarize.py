"""Rebuild results/summary.csv from the completed three-town experiment."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

from experiment import COUNTS, TOWNS


def summarize(folder):
    with (folder / "routes.csv").open() as stream:
        routes = list(csv.DictReader(stream))
    pairs = [(r["start"], r["goal"]) for r in routes]
    assert len(set(pairs)) == len(routes) == 500
    assert all(s != t for s, t in pairs)
    assert min(float(r["meters"]) for r in routes) >= 500
    baseline = mean(int(r["dijkstra"]) for r in routes)

    groups = defaultdict(list)
    with (folder / "queries.csv").open() as stream:
        for r in csv.DictReader(stream):
            key = int(r["k"]), int(r["seed"]), r["strategy"]
            group = groups[key]
            assert pairs[len(group)] == (r["start"], r["goal"])
            group.append(int(r["expanded"]))
    placements = {}
    with (folder / "trials.csv").open() as stream:
        for r in csv.DictReader(stream):
            key = int(r["k"]), int(r["seed"]), r["strategy"]
            assert key not in placements and len(groups[key]) == 500
            assert mean(groups[key]) == float(r["mean_expanded"])
            placements[key] = r["landmarks"].split()
    assert len(placements) == len(groups) == 240
    for seed in range(20):
        assert groups[1, seed, "random"] == groups[1, seed, "spread"]
        assert placements[1, seed, "random"] == placements[1, seed, "spread"]
        for strategy in ("random", "spread"):
            for k in COUNTS:
                ids = placements[k, seed, strategy]
                assert len(set(ids)) == k
                assert ids == placements[max(COUNTS), seed, strategy][:k]
    for k in COUNTS:
        random, spread = [
            [mean(groups[k, seed, strategy]) for seed in range(20)]
            for strategy in ("random", "spread")]
        wins = sum(a > b for a, b in zip(random, spread))
        ties = sum(a == b for a, b in zip(random, spread))
        yield (folder.name, k, baseline, mean(random), mean(spread), wins, ties)


if __name__ == "__main__":
    rows = [row for town in TOWNS for row in summarize(Path("results") / town)]
    with open("results/summary.csv", "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["town", "k", "dijkstra", "random", "spread", "spread_wins", "ties"])
        writer.writerows(rows)
