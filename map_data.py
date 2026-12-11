
# AI-generated initial implementation for graph conversion.

import networkx as nx
import csv
import math

from download_map import DATA, download_map


def build_graph(raw):

    graph = nx.Graph()

    graph.graph.update(raw.graph)
    graph.add_nodes_from(raw.nodes(data=True))

    for u, v, data in raw.edges(data=True):

        length = float(data["length"])

        if u == v or not math.isfinite(length) or length <= 0:
            continue

        # Keep the shortest road between two nodes
        if not graph.has_edge(u, v) or length < graph[u][v]["length"]:
            graph.add_edge(
                u, v,
                length=length,
                name=data.get("name", "")
            )

    # Keep the largest connected component
    largest = max(nx.connected_components(graph), key=len)

    return graph.subgraph(largest).copy()


def load_map():
    return build_graph(download_map())


def export_csv(graph):

    with (DATA / "carlisle_nodes.csv").open("w", newline="") as f:

        writer = csv.writer(f)
        writer.writerow(["node_id", "latitude", "longitude"])

        for node, data in graph.nodes(data=True):
            writer.writerow([node, data["y"], data["x"]])

    with (DATA / "carlisle_edges.csv").open("w", newline="") as f:

        writer = csv.writer(f)
        writer.writerow(["from_node", "to_node", "street", "length_m"])

        for u, v, data in graph.edges(data=True):
            writer.writerow([u, v, data["name"], data["length"]])


if __name__ == "__main__":

    graph = load_map()

    export_csv(graph)

    print("Total nodes:", graph.number_of_nodes())
    print("Total undirected edges:", graph.number_of_edges())
    print("Connected:", nx.is_connected(graph))
    print("Directed:", graph.is_directed())
    print("CSV files created successfully!")
