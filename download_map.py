# AI-generated initial implementation for road network extraction.

import osmnx as ox
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
MAP_FILE = DATA / "carlisle.graphml"


def download_map():

    DATA.mkdir(exist_ok=True)

    # Load existing map
    if MAP_FILE.exists():
        print("Loading saved Carlisle map...")
        return ox.io.load_graphml(MAP_FILE)

    # Download road network from OpenStreetMap
    print("Downloading Carlisle road network...")

    graph = ox.graph_from_place(
        "Carlisle, Cumberland County, Pennsylvania, USA",
        network_type="drive",
        simplify=True
    )

    ox.io.save_graphml(graph, filepath=MAP_FILE)

    print("Map downloaded successfully!")

    return graph


if __name__ == "__main__":

    graph = download_map()

    print("Number of nodes:", graph.number_of_nodes())
    print("Number of directed edges:", graph.number_of_edges())