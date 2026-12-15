# graph-centrality-brandes

Brandes' algorithm for betweenness centrality, plus closeness and degree, on unweighted graphs. The
demo checks the implementation against known graphs and against an exact pair-by-pair count, then
runs it on a 400-node graph where brute force is not worth attempting.

## Layout

```
centrality/brandes.py  betweenness (Brandes), closeness, degree
tests/test_brandes.py  7 tests: path and star graphs, normalisation, brute-force agreement
demo.py              the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
graphs with a known answer
graph           node  betweenness  closeness  degree
path of 5          0          0.0      0.400       1
path of 5          1          3.0      0.571       2
path of 5          2          4.0      0.667       2
star of 6          0         10.0      1.000       5
star of 6          1          0.0      0.556       1
star of 6          2          0.0      0.556       1

Brandes against brute-force path counting on random graphs
 nodes  edges  brandes ms  brute ms  max diff
     8     15        0.08       0.3   0.0e+00
    12     20        0.14       0.8   1.8e-15
    16     36        0.26       2.1   7.1e-15

a bigger random graph, where brute force is not worth running
  400 nodes, 1630 edges: 235 ms
  most central: [(320, 0.019), (309, 0.019), (4, 0.018), (37, 0.018), (8, 0.018)]
  least central: [(396, 0.0), (359, 0.0), (386, 0.0)]
```

`python -m pytest -q`:

```
7 passed in 0.01s
```

## What the numbers say

- The known answers come out exactly: on a path of five nodes the centre scores 4.0 and its
  neighbours 3.0, and on a star of six the hub scores 10.0 (every pair of leaves) while the leaves
  score 0.
- Against an exact sigma_sv * sigma_vt / sigma_st count, the largest disagreement on random graphs of
  8, 12 and 16 nodes is 7.1e-15, which is floating-point noise.
- Brandes is 4 to 8 times faster than the exact count on those small graphs, and the gap widens with
  size: 400 nodes and 1,630 edges take 235 ms.
- On the 400-node graph the most central nodes score 0.019 and the least score 0.0, which is what a
  sparse random graph looks like: no hubs, no bridges worth naming.

## Limits

- Unweighted graphs only. Weighted betweenness needs Dijkstra inside the same loop, which changes the
  BFS into a priority queue pass.
- Normalisation divides by (n-1)(n-2), the standard factor; other conventions exist and are not
  offered.
- No approximation for large graphs (sampling sources), no edge betweenness, no community detection.
- Graph input is a dict of lists, rebuilt on every call; a CSR adjacency would be faster.
