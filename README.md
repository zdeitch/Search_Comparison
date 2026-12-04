## FP1

We will investigate how landmark placement affects A* search on road networks. Our question is whether A* explores fewer intersections when we choose four landmarks spread across the map than when we choose four landmarks at random. We also want to see whether the same strategy works better across different maps.

We will use road maps from OpenStreetMap and represent each map as a graph. Intersections will be vertices, and roads will be undirected edges weighted by length. For each landmark, we will use Dijkstra's algorithm to find its shortest road distance to every intersection. A* can then use those distances to estimate how far it still has to go. For example, if a landmark is 8 km from our current intersection and 3 km from our destination, then we still have at least 5 km to travel. A* will use the largest such estimate from our four landmarks.

Our first coding milestone is to get Dijkstra's algorithm and landmark-based A* working on one map and verify that they find the same shortest-route distance. Once that works, we can run the same code on maps from other towns or cities.

On each map, we will test both strategies on the same start and destination pairs. To spread out the landmarks, we will pick one intersection at random, then repeatedly choose the intersection farthest by road from its nearest existing landmark until we have four. We will compare that strategy with several randomly chosen sets of four. For each route, we will count how many intersections A* expands before reaching the destination. This will let us see how much landmark placement matters on each map and whether the pattern holds across maps.
