import argparse
from pathlib import Path

import osmnx as ox

DATA = Path(__file__).resolve().parent / "data"
PLACES = {
    "carlisle": "Carlisle, Cumberland County, Pennsylvania, USA",
    "harrisburg": "Harrisburg, Dauphin County, Pennsylvania, USA",
    "gettysburg": "Gettysburg, Adams County, Pennsylvania, USA",
}


def map_argument():
    parser = argparse.ArgumentParser()
    parser.add_argument("town", nargs="?", default="carlisle", choices=PLACES)
    return parser.parse_args().town


def download_map(town="carlisle"):
    place = PLACES[town]
    DATA.mkdir(exist_ok=True)
    cache = DATA / f"{town}.graphml"
    if cache.exists():
        print(f"Loading {cache.name}")
        return ox.io.load_graphml(cache)

    print(f"Downloading {place}")
    graph = ox.graph_from_place(place, network_type="drive", simplify=True)
    ox.io.save_graphml(graph, filepath=cache)
    return graph


if __name__ == "__main__":
    graph = download_map(map_argument())
    print("Number of nodes:", graph.number_of_nodes())
    print("Number of directed edges:", graph.number_of_edges())
