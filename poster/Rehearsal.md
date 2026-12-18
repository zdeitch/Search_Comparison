# Ten-minute poster walkthrough

## 0–1 min · Start with the lower middle map
“Each search found a 2.10 km path. Why did Dijkstra examine 318 nodes while these two A* searches examined 74 and 57?” The example was selected for counts near the respective seed-0 means. Ask whether this pattern holds across cities and how landmark number and position affect it.

## 1–3 min · Point to the diamond
A landmark is any reference vertex. Its table gives shortest road distances to all vertices, including future goals. It need never lie on the chosen path. Trace C–D–G at 8 + 5 = 13. C–A costs 4. If A–G cost only 8, we could beat 13 via A. Thus 4 + x ≥ 13 and x ≥ 9. The actual cost is 10.

Why absolute value? Swap A and G to get the other inequality. That relies on equal forward and reverse distances. The maximum of several lower bounds is still a lower bound. A* orders the frontier by known cost plus this estimate. Dijkstra uses a zero estimate. A node counts as expanded when we examine its neighbors, excluding the goal.

## 3–5 min · Point to the two landmark maps
We used OSMnx and OpenStreetMap. We removed direction restrictions, kept the shortest parallel road and the largest connected component. Edge weights are meters. These experiments model undirected networks, so they cannot give legal driving directions.

Run single-source Dijkstra once per landmark. Random placement samples distinct nodes. Farthest-first looks up each candidate’s distance to its nearest landmark, then takes the largest of those minima. We reuse those tables during queries. Selection uses a minimum across landmarks. The heuristic uses a maximum across bounds.

## 5–7 min · Explain the controls
In each town we sampled 500 unique ordered pairs uniformly with seed 2026, rejecting self-pairs and shortest distances below 500 m. Reverse trips were eligible. This focuses on longer trips and limits generalization. We reused the exact same pairs for every strategy and compared path lengths to NetworkX.

Twenty placement seeds vary the landmark input. Both strategies start at the same point and tie at one landmark. Each larger set keeps earlier selections. Three towns × 500 trips × 20 seeds × 6 counts × 2 strategies = 360,000 A* queries on 1,500 sampled trips.

## 7–9 min · Read the two results figures
Four farthest-first landmarks reduced mean expansions by 80.6% in Carlisle, 80.6% in Gettysburg and 77.7% in Harrisburg. The lower graph divides A* expansions by the town's Dijkstra mean. A point at 20% means 80% fewer expansions. Shading is one standard deviation across placement averages, not a confidence interval.

At two landmarks Harrisburg favored random. Farthest-first spreads landmarks across the graph but does not optimize the bound for each trip. We did not isolate the cause. From four onward farthest-first won on average in every town. Gains diminished as counts rose.

## 9–10 min · Return to the opening question
Better bounds can focus the search. Each extra landmark costs one full Dijkstra run and one stored distance per vertex. With k landmarks, storage is O(kV) and each heuristic computation is O(k). We built 32 tables per strategy and seed and reused prefixes. A single trip might favor plain Dijkstra. Many queries share the initial cost. We measured expansions only. To find when preprocessing pays off, time it separately and divide by the average seconds saved per query, provided there is a positive saving.
