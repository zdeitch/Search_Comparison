## FP1

We will investigate how landmark placement affects A* search on road networks. Our question is whether A* explores fewer intersections when we choose four landmarks spread across the map than when we choose four landmarks at random. We also want to see whether the same strategy works better across different maps.

We will use road maps from OpenStreetMap and represent each map as a graph. Intersections will be vertices, and roads will be undirected edges weighted by length. For each landmark, we will use Dijkstra's algorithm to find its shortest road distance to every intersection. A* can then use those distances to estimate how far it still has to go. For example, if a landmark is 8 km from our current intersection and 3 km from our destination, then we still have at least 5 km to travel. A* will use the largest such estimate from our four landmarks.

Our first coding milestone is to get Dijkstra's algorithm and landmark-based A* working on one map and verify that they find the same shortest-route distance. Once that works, we can run the same code on maps from other towns or cities.

On each map, we will test both strategies on the same start and destination pairs. To spread out the landmarks, we will pick one intersection at random, then repeatedly choose the intersection farthest by road from its nearest existing landmark until we have four. We will compare that strategy with several randomly chosen sets of four. For each route, we will count how many intersections A* expands before reaching the destination. This will let us see how much landmark placement matters on each map and whether the pattern holds across maps.

## FP2

We have completed the coding milestone described in FP1. We implemented Dijkstra's algorithm and landmark-based A* on the Carlisle road network, which contains 517 nodes and 766 undirected edges weighted by road length. Our code supports both random selection of four landmarks and the spread-out selection strategy proposed in FP1. Landmark distances are precomputed using NetworkX's single-source Dijkstra implementation. Both search algorithms return a route, its distance, and the number of intersections expanded.

For our preliminary experiment, we tested 100 start–destination pairs using random seed 0 and one set of four landmarks per strategy. Our Dijkstra implementation and both A* strategies returned shortest-route distances matching NetworkX's reference implementation for every pair. We also verified the reconstructed route lengths, and all three automated correctness tests passed. Average expansion counts were 262.75 for Dijkstra, 75.15 for A* with random landmarks, and 56.01 for A* with spread-out landmarks. These counts exclude the destination and do not include landmark preprocessing. Spread-out landmarks required fewer expansions in this initial run, but one landmark set per strategy on one map is not enough to establish a general advantage.

Next, we plan to repeat the comparison with several random landmark sets and additional route samples, using the same start–destination pairs for both strategies within each comparison. We will also test additional town or city maps to investigate whether the pattern holds across road networks. We plan to summarize expansion counts and distinguish landmark preprocessing costs from search costs.

Our proposed timeline is to complete the remaining experiments and prepare tables and charts over the next two days, then draft the written report during the following two days. After analyzing the results, we will prepare the presentation or poster and reserve the final day before the relevant deadline for report revisions and presentation rehearsal. We will adjust this schedule to the final submission and presentation dates.

## Running the coding milestone

`search.py` implements Dijkstra and landmark-based A* with route reconstruction
and expansion counts. Landmark preprocessing uses NetworkX's single-source
Dijkstra. Both random and farthest-first (spread-out) landmark selection are
available. These algorithms assume a simple, connected, undirected graph with
finite positive `length` weights. Precomputed tables must come from the same
unchanged graph used for search.

For current node v, destination t, and landmarks L, the heuristic is:

```text
h(v) = max over L of |d(L, v) - d(L, t)|
```

Here d is shortest road distance, not straight-line distance. The triangle
inequality makes each difference a lower bound on the remaining distance.
Taking the largest bound keeps it admissible and consistent on our undirected
graph. For example, landmark distances of 8 km and 3 km imply at least 5 km
remaining. Road direction restrictions are intentionally discarded by this
project's graph conversion; this is not a driving-directions system.

From the project directory, run:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest test_search.py
python3 check_milestone.py --pairs 100 --seed 0
```

The milestone checker uses the saved Carlisle CSVs, so no map download or plot
window is needed. It checks our Dijkstra and both A* strategies against
NetworkX's reference shortest distances and verifies reconstructed path lengths.
Expansions count nodes whose neighbors are examined, excluding the destination;
landmark preprocessing is not included in this count.

The initial run (100 pairs, seed 0, four landmarks per strategy) passed all
route checks on 517 nodes and 766 edges. Mean expansions were:

| Search | Mean expanded nodes |
| --- | ---: |
| Dijkstra | 262.75 |
| A*, random landmarks | 75.15 |
| A*, spread-out landmarks | 56.01 |

This completes the FP1 coding milestone on one map. These are preliminary
results from one landmark set per strategy, not evidence of a general advantage.
Further experiments should repeat random landmark sets and route samples,
include other maps, and distinguish preprocessing costs from query costs.
