#!/usr/bin/env python3
"""
generate_2connected_subgraphs.py

Generates a random 2-connected simple undirected graph on n vertices.
Outputs:
 - The original graph printed in the console
 - A PNG image for each subgraph G - v, saved in the local directory
"""

from __future__ import annotations
import random
import argparse
from typing import Dict, Set, List, Tuple
import math
import matplotlib.pyplot as plt

Edge = Tuple[int, int]


# -------------------------------------------------------
# Graph Utilities
# -------------------------------------------------------

def make_empty_graph(n: int) -> Dict[int, Set[int]]:
    return {i: set() for i in range(n)}

def add_edge(g: Dict[int, Set[int]], u: int, v: int) -> None:
    if u != v:
        g[u].add(v)
        g[v].add(u)

def edges_from_graph(g: Dict[int, Set[int]]) -> List[Edge]:
    edges = []
    for u in sorted(g.keys()):
        for v in sorted(g[u]):
            if u < v:
                edges.append((u, v))
    return edges

def random_simple_graph(n: int, p: float) -> Dict[int, Set[int]]:
    g = make_empty_graph(n)
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < p:
                add_edge(g, u, v)
    return g


# -------------------------------------------------------
# Connectivity + Articulation Points (DFS)
# -------------------------------------------------------

def is_connected(g: Dict[int, Set[int]]) -> bool:
    if not g:
        return True
    start = next(iter(g.keys()))
    seen = set([start])
    stack = [start]
    while stack:
        u = stack.pop()
        for v in g[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(g)

def articulation_points(g: Dict[int, Set[int]]) -> Set[int]:
    time = 0
    disc = {u: -1 for u in g}
    low = {u: -1 for u in g}
    parent = {u: None for u in g}
    aps = set()

    def dfs(u: int):
        nonlocal time
        disc[u] = low[u] = time
        time += 1
        children = 0
        for v in g[u]:
            if disc[v] == -1:
                parent[v] = u
                children += 1
                dfs(v)
                low[u] = min(low[u], low[v])
                if parent[u] is None and children > 1:
                    aps.add(u)
                if parent[u] is not None and low[v] >= disc[u]:
                    aps.add(u)
            elif v != parent[u]:
                low[u] = min(low[u], disc[v])

    for u in g:
        if disc[u] == -1:
            dfs(u)
    return aps

def is_biconnected(g: Dict[int, Set[int]]) -> bool:
    return len(g) >= 3 and is_connected(g) and len(articulation_points(g)) == 0


def generate_biconnected(n: int, p: float, max_tries: int = 5000) -> Dict[int, Set[int]]:
    for _ in range(max_tries):
        g = random_simple_graph(n, p)
        if is_biconnected(g):
            return g
    raise RuntimeError("Failed to generate a 2-connected graph. Try increasing p.")


# -------------------------------------------------------
# Graph Drawing
# -------------------------------------------------------

def draw_graph(g: Dict[int, Set[int]], filename: str):
    n = len(g)
    coords = {}
    for i in range(n):
        angle = 2 * math.pi * i / n
        coords[i] = (math.cos(angle), math.sin(angle))

    plt.figure(figsize=(5, 5))

    # Draw edges
    for u in g:
        for v in g[u]:
            if u < v:
                x1, y1 = coords[u]
                x2, y2 = coords[v]
                plt.plot([x1, x2], [y1, y2])

    # Draw nodes
    xs = [coords[i][0] for i in g]
    ys = [coords[i][1] for i in g]
    plt.scatter(xs, ys)

    # Labels
    for i, (x, y) in coords.items():
        plt.text(x, y, str(i), fontsize=12, ha='center', va='center')

    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight')
    plt.close()


# -------------------------------------------------------
# Subgraph Handling
# -------------------------------------------------------

def reindex_graph(g: Dict[int, Set[int]]) -> Dict[int, Set[int]]:
    """Convert old labels to consecutive integers 0..n-1."""
    mapping = {old: i for i, old in enumerate(sorted(g))}
    newg = {mapping[u]: {mapping[v] for v in g[u]} for u in g}
    return newg

def subgraph_minus_vertex(g: Dict[int, Set[int]], removed: int) -> Dict[int, Set[int]]:
    sg = {u: {v for v in g[u] if v != removed} for u in g if u != removed}
    return reindex_graph(sg)


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Generate graph pictures instead of text.")
    parser.add_argument("-n", "--nodes", type=int, default=6)
    parser.add_argument("-p", "--prob", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    g = generate_biconnected(args.nodes, args.prob)
    edges = edges_from_graph(g)

    print("===== ORIGINAL GRAPH =====")
    print("Vertices:", sorted(g.keys()))
    print("Edges:", edges)
    print("==========================\n")

    # Draw original graph
    draw_graph(reindex_graph(g), "original_graph.png")
    print("Saved original_graph.png")

    # Draw each subgraph G - v
    for v in sorted(g.keys()):
        sg = subgraph_minus_vertex(g, v)
        filename = f"subgraph_minus_v_{v}.png"
        draw_graph(sg, filename)
        print(f"Saved {filename}")


if __name__ == "__main__":
    main()

