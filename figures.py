"""Run after summarize.py. All layout coordinates are in physical inches."""
import csv
from math import cos, radians
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.transforms import Bbox

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
INK, RANDOM, SPREAD = "#153449", "#B54814", "#00776D"
plt.rcParams.update({"font.size": 14, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42})


def rows(name):
    with (ROOT / name).open() as stream:
        return list(csv.DictReader(stream))


def label(fig, x, y, text, size=14, color=INK, **kwargs):
    fig.text((x + .5)/11, (y + 1)/8.5, text, fontsize=size, color=color,
             va="center", **kwargs)


def panel(fig, x, y, w, h):
    return fig.add_axes([(x+.5)/11, (y+1)/8.5, w/11, h/8.5])


def sheet(title, subtitle):
    fig = plt.figure(figsize=(11, 8.5))
    label(fig, .2, 6.08, title, 23, weight="bold")
    label(fig, .2, 5.60, subtitle)
    return fig


def baseline(data):
    fig = sheet("Four landmarks reduced node expansions",
                "Mean nodes expanded per route   /   500 routes per town, 20 placements per strategy")
    ax = panel(fig, 1.82, .71, 7.14, 4.54)
    for i, (key, title, color) in enumerate([
            ("dijkstra", "Dijkstra", INK), ("random", "A* random", RANDOM),
            ("spread", "A* farthest-first", SPREAD)]):
        label(fig, [1.55, 4, 6.8][i], .25, title, 15, color, weight="bold")
        for j, records in enumerate(data.values()):
            value = float(records[4][key])
            y = 2-j + (1-i)*.245
            ax.barh(y, value, height=.205, color=color)
            ax.text(value+10, y, f"{value:.1f}", va="center", color=color, weight="bold")
    ax.set_yticks([2,1,0], [t.title() for t in data], weight="bold")
    ax.set_xlim(0,900)
    ax.set_xticks(range(0,901,200))
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#D2DFE3")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    return fig


def quantity(data):
    fig = sheet("More landmarks reduced average expansions",
                "Nodes expanded as a percentage of each town’s Dijkstra mean   /   Lower is better")
    label(fig, .9, 5.08, "●  Random", 15, RANDOM, weight="bold")
    label(fig, 3.15, 5.08, "■  Farthest-first", 15, SPREAD, weight="bold")
    label(fig, 6.3, 5.08, "Bands show ±1 SD across seeds", 12)
    for j, (town, records) in enumerate(data.items()):
        ax = panel(fig, .78+j*3.13, 1.05, 2.75, 3.34)
        ax.set_title(town.title(), size=16, weight="bold", color=INK)
        for key, color, style in [("random", RANDOM, "o-"), ("spread", SPREAD, "s--")]:
            values = [100*float(r[key])/float(r["dijkstra"]) for r in records.values()]
            from statistics import pstdev
            trials = rows(f"results/{town}/trials.csv")
            sd = [100*pstdev(float(t["mean_expanded"]) for t in trials
                             if t["strategy"] == key and int(t["k"]) == k)
                  / float(r["dijkstra"]) for k, r in records.items()]
            ax.fill_between(range(6), [v-d for v,d in zip(values,sd)],
                            [v+d for v,d in zip(values,sd)], color=color, alpha=.16)
            ax.plot(range(6), values, style, lw=2.5, ms=8 if key=="random" else 5, color=color)
        ax.set_xticks(range(6), list(records))
        ax.set_ylim(0,70)
        ax.set_yticks([0,20,40,60], ["0%", "20%", "40%", "60%"] if j==0 else [""]*4)
        ax.grid(axis="y", color="#D2DFE3")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    label(fig, 5, .47, "Number of landmarks", 15, ha="center", weight="bold")
    return fig


def street_map():
    nodes = rows("data/carlisle_nodes.csv")
    scale = cos(radians(float(nodes[0]["latitude"])))
    xy = {r["node_id"]: (float(r["longitude"])*scale, float(r["latitude"])) for r in nodes}
    edges = [(xy[r["from_node"]], xy[r["to_node"]]) for r in rows("data/carlisle_edges.csv")]
    return xy, edges


def placement():
    fig = sheet("Two ways to place four landmarks in Carlisle",
                "Both strategies start at point 1. Numbers show the order of selection for seed 0.")
    xy, edges = street_map()
    trials = rows("results/carlisle/trials.csv")
    for i, (strategy, title, color) in enumerate([
            ("random", "Random", RANDOM), ("spread", "Farthest-first", SPREAD)]):
        ax = panel(fig, .1+5*i, .94, 4.8, 3.81)
        ax.add_collection(LineCollection(edges, colors="#708897", linewidths=1))
        ax.autoscale()
        ax.margins(.09)
        ax.set_aspect("equal")
        ax.axis("off")
        row = next(r for r in trials if r["strategy"]==strategy and r["seed"]=="0" and r["k"]=="4")
        for n, node in enumerate(row["landmarks"].split(), 1):
            ax.text(*xy[node], str(n), ha="center", va="center", color="white", weight="bold",
                    bbox=dict(boxstyle="circle,pad=.26", fc=color, ec="white", lw=1.5))
        label(fig, 2.5+5*i, 4.99, title, 18, color, ha="center", weight="bold")
        label(fig, 2.5+5*i, .77, f"{float(row['mean_expanded']):.1f} nodes per route",
              16, color, ha="center", weight="bold")
    label(fig, 5, .25, "One example placement  •  Edges join endpoints  •  © OpenStreetMap contributors", 12, ha="center")
    return fig


def search_example():
    from statistics import mean
    from math import isclose
    from check_milestone import load_csv_graph
    from dijkstra import _search
    from landmarks import build_landmarked_graph
    from landmark_astar import landmark_heuristic

    graph = load_csv_graph(ROOT / "data")
    xy, edges = street_map()
    routes = rows("results/carlisle/routes.csv")
    counts = {"dijkstra": [int(r["dijkstra"]) for r in routes], "random": [], "spread": []}
    with (ROOT / "results/carlisle/queries.csv").open() as stream:
        for r in csv.DictReader(stream):
            if r["seed"] == "0" and r["k"] == "4":
                counts[r["strategy"]].append(int(r["expanded"]))
    # Choose the route closest to the three respective means in relative terms.
    averages = [mean(c) for c in counts.values()]
    i = min(range(len(routes)), key=lambda n: sum(
        (c[n]/avg-1)**2 for c, avg in zip(counts.values(), averages)))
    row = routes[i]
    start, goal = int(row["start"]), int(row["goal"])
    fig = sheet("One Carlisle trip, three searches",
                f"Shortest distance {float(row['meters'])/1000:.2f} km   /   Four landmarks per A* search, seed 0")
    for j, (key, name, color) in enumerate([
            ("dijkstra", "Dijkstra", INK), ("random", "A* random", RANDOM),
            ("spread", "A* farthest-first", SPREAD)]):
        tables = {} if j == 0 else build_landmarked_graph(graph, 4, key, 0).distances
        trace = []
        result = _search(graph, start, goal, lambda v: landmark_heuristic(tables, v, goal),
                         trace=trace)
        assert len(trace) == result.expanded == counts[key][i]
        assert isclose(result.distance, float(row["meters"]))
        center = 1.7 + 3.3*j
        label(fig, center, 4.8, name, 16, color, weight="bold", ha="center")
        ax = panel(fig, center-1.59, 1.73, 3.18, 2.92)
        ax.add_collection(LineCollection(edges, colors="#b8c4cc", linewidths=.72))
        ax.scatter(*zip(*(xy[str(n)] for n in trace)), s=13, color=color, zorder=1.5, linewidths=0)
        ax.plot(*zip(*(xy[str(n)] for n in result.path)), color="#7B2089", lw=2.6)
        for node, symbol in [(start, "o"), (goal, "s")]:
            ax.scatter(*xy[str(node)], marker=symbol, color="#7B2089", s=82,
                       edgecolor="white", zorder=5)
        ax.set_aspect("equal")
        ax.axis("off")
        label(fig, center, 1.55, f"{len(trace)} expansions", 16, color,
              weight="bold", ha="center")
    label(fig, 5, .92, "Colored dots show expanded nodes. Purple marks the path from ● to ■.",
          14, ha="center")
    label(fig, 5, .33, "Edges join endpoints   •   © OpenStreetMap contributors", 11, ha="center")
    return fig


def export(fig, name, packet):
    # Fixed crop preserves exact dimensions even when labels change.
    crop = Bbox.from_bounds(.5, 1, 10, 6.5)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches=crop, dpi=300)
    def line(x, y, u, v):
        fig.add_artist(Line2D([x/11,u/11], [y/8.5,v/8.5], transform=fig.transFigure,
                               color=INK, lw=.75))
    for x, dx in [(.5,-1),(10.5,1)]:
        for y, dy in [(1,-1),(7.5,1)]:
            line(x,y+dy*.04,x,y+dy*.22)
            line(x+dx*.04,y,x+dx*.18,y)
    line(1,.55,2,.55)
    for x in (1,2):
        line(x,.49,x,.61)
    label(fig, 1.65, -.45, "1 inch check     •     Print at 100%     •     Trim to 10 × 6.5 inches", 11)
    packet.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    data = {}
    for r in rows("results/summary.csv"):
        data.setdefault(r["town"], {})[int(r["k"])] = r
    with PdfPages(OUT / "print-letter.pdf") as packet:
        export(baseline(data), "baseline", packet)
        export(quantity(data), "quantity", packet)
        export(placement(), "placement", packet)
        export(search_example(), "search", packet)
