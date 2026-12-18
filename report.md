# How landmark placement affects A* search in Carlisle, Pennsylvania

Working draft · [Team names] · OpenAI Codex drafted the text and conducted the follow-up analysis. Human review pending.

## Introduction

A road network can support many shortest-path queries. If the network stays fixed, we can compute distances from a few reference points once and reuse them to guide later searches. This raises a design question. Given the same number of reference points, how much does their placement matter?

We studied the landmark approach described by Goldberg and Harrelson [1] on an undirected road network. We expected geographically dispersed landmarks to give useful estimates for more trips than randomly selected landmarks. We measured dispersion by shortest road distance. Our primary comparison used four landmarks. Additional experiments with two and eight tested whether the observed advantage depended on the number of landmarks.

## Methods

### Road network

The project uses OSMnx [2] to request a simplified driving network for Carlisle, Cumberland County, Pennsylvania, from OpenStreetMap [3]. The original download is cached as GraphML. The conversion script drops self-loops and edges with invalid or nonpositive lengths. It ignores road directions, retains the shortest edge between each pair of nodes and keeps the largest connected component. The resulting CSV files contain 517 nodes and 766 edges weighted in meters. Nodes may include dead ends as well as intersections. Ignoring one-way restrictions makes distances symmetric and limits the interpretation of routes as driving directions.

### Search and landmark selection

Both searches use the same priority queue. Dijkstra prioritizes the known cost from the start, g(v). A* adds an estimate h(v) of the distance to the goal t. For each landmark L the pilot used NetworkX [4] to compute distances to all nodes. Repeating the pilot with our own single-source Dijkstra produced identical route and trial CSVs. We set

    h(v) = max over landmarks L of |d(L,v) − d(L,t)|.

The triangle inequality bounds each absolute difference by d(v,t). The maximum therefore cannot overestimate the remaining distance. Across an edge of length c, each bound changes by at most c, so their maximum is also consistent. The implementation skips outdated queue entries and reconstructs the route using a predecessor dictionary.

Random placement samples distinct nodes uniformly. Spread placement starts with a random node. At each step it computes each candidate's distance to its nearest selected landmark and chooses the candidate with the largest value. Both strategies compute k single-source distance tables. Spread reuses these tables for selection but performs additional scans of candidate nodes.

### Paired experiment

Our preliminary experiment used one seed and 100 trips. It produced means of 75.15 and 56.01 expansions for random and spread placement with four landmarks. Reusing seed 0 for both routes and placement made the first trip connect two random landmarks. We separated the route and placement seeds for the follow-up.

We sampled 500 distinct ordered start–goal pairs uniformly without replacement from 517 × 516 possibilities using Python's random generator with seed 2026. Reverse trips were eligible. Every configuration used the same trips. For each landmark count we compared seeds 0 through 19, sharing the first landmark within each pair of strategies. We reused seeds across counts. These trials measure placement variability conditional on one route sample.

We counted an expansion when the search examined a node's neighbors, excluding the goal. For each placement we averaged the 500 counts. A win means a lower mean for spread than for random at the same seed and count. We compared each returned distance and reconstructed path length to NetworkX Dijkstra and checked both endpoints.

## Results

Dijkstra averaged 254.45 expansions. All 500 Dijkstra queries and 60,000 A* queries passed the checks. The table gives means across 20 placements and ranges of placement means in parentheses. Reductions use unrounded means.

| Landmarks | Random | Spread | Reduction | Spread wins |
|---:|---:|---:|---:|---:|
| 2 | 90.00 (65.72–124.09) | 85.75 (65.25–112.72) | 4.7% | 9/20 |
| 4 | 61.06 (43.98–101.61) | 47.14 (39.35–51.48) | 22.8% | 19/20 |
| 8 | 41.11 (31.97–49.05) | 30.77 (28.12–33.17) | 25.1% | 20/20 |

At two landmarks, the size of the savings in winning trials outweighed the losses in more numerous losing trials. At four landmarks, even the worst spread placement averaged fewer expansions than the average random placement. The best random placement still beat some spread placements. This distinction matters when choosing landmarks once for repeated use.

## Conclusions

For the sampled Carlisle trips, farthest-first placement was a reliable choice at four and eight landmarks. Increasing from four to eight spread landmarks saved about 16 expansions per trip while doubling storage from 2,068 to 4,136 distance entries. Each estimate also examines twice as many tables. Expansion counts alone cannot establish a runtime improvement.

The study covers one town and samples endpoints uniformly, giving little information about actual traffic demand. A replication on a second network with the same sampling protocol would test whether the pattern survives a change of road layout. Repeating route samples would help distinguish sensitivity to trips from sensitivity to landmark choice.

## Bibliography

1. Goldberg, A., and Harrelson, C. (2004). [Computing the Shortest Path: A* Search Meets Graph Theory](https://www.microsoft.com/en-us/research/publication/computing-the-shortest-path-a-search-meets-graph-theory/). Microsoft Research, MSR-TR-2004-24.
2. OSMnx. [User reference, graph_from_place](https://osmnx.readthedocs.io/en/stable/user-reference.html#osmnx.graph.graph_from_place).
3. © OpenStreetMap contributors. [OpenStreetMap data and licensing](https://www.openstreetmap.org/copyright). Carlisle, Pennsylvania. Open Database License.
4. NetworkX. [Dijkstra single-source shortest path lengths](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.weighted.single_source_dijkstra_path_length.html).

## Contributions of Team Members

Replace the template with one row per person per task using actual hours. Include coding, verification, analysis, writing and presentation work where applicable.

| Team member | Human work and decisions | AI assistance | Hours |
|---|---|---|---:|
| [Name] | [Specific task] | [Tool and extent of use] | [Actual time] |
