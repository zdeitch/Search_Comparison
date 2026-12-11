
# AI-generated initial implementation for map validation.

import networkx as nx
import osmnx as ox
import matplotlib.pyplot as plt

from map_data import DATA, load_map


def main():

    graph = load_map()

    # Check the graph
    assert nx.is_connected(graph)
    assert not graph.is_directed()
    assert all(
        data["length"] > 0
        for _, _, data in graph.edges(data=True)
    )

    # Select start and destination
    start = ox.distance.nearest_nodes(
        graph, X=-77.1950, Y=40.2020
    )

    goal = ox.distance.nearest_nodes(
        graph, X=-77.1850, Y=40.2015
    )

    assert start != goal

    # Test the shortest path
    path = nx.dijkstra_path(
        graph, start, goal, weight="length"
    )

    distance = nx.path_weight(
        graph, path, weight="length"
    )

    print("Start node:", start)
    print("Destination node:", goal)
    print("Shortest path:", path)
    print("Edges traveled:", len(path) - 1)
    print("Total distance:", round(distance, 2), "meters")

    # Get the coordinates of each node
    pos = {}

    for node, data in graph.nodes(data=True):
        pos[node] = (data["x"], data["y"])

    fig, ax = plt.subplots(figsize=(12, 10))

    # Draw the road network
    nx.draw(
        graph, pos,
        ax=ax,
        node_size=5,
        node_color="black",
        edge_color="gray",
        width=0.7
    )

    # Highlight the shortest path
    path_edges = list(zip(path[:-1], path[1:]))

    nx.draw_networkx_edges(
        graph, pos,
        ax=ax,
        edgelist=path_edges,
        edge_color="blue",
        width=3
    )

    # Highlight start and destination
    nx.draw_networkx_nodes(
        graph, pos,
        ax=ax,
        nodelist=[start, goal],
        node_color=["green", "red"],
        node_size=100
    )

    nx.draw_networkx_labels(
        graph, pos,
        ax=ax,
        labels={start: "Start", goal: "Destination"},
        font_size=9
    )

    ax.set_title("Carlisle Road Network")
    ax.set_aspect(1 / 0.764)

    fig.text(
        0.5, 0.02,
        "Map data © OpenStreetMap contributors",
        ha="center"
    )

    plt.savefig(
        DATA / "carlisle_route.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.show()


if __name__ == "__main__":
    main()
