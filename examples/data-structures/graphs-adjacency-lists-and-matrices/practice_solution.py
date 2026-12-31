from pathlib import Path
from runpy import run_path


def degrees(adjacent):
    return [len(neighbors) for neighbors in adjacent]


def undirected_edges(adjacent):
    return [
        (source, target)
        for source, neighbors in enumerate(adjacent)
        for target in neighbors
        if source < target
    ]


def from_matrix(matrix):
    return [
        [target for target, exists in enumerate(row) if exists]
        for row in matrix
    ]


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    adjacent = demo["make_adjacency_lists"](4, [(0, 1), (0, 2), (1, 2)])
    matrix = demo["to_matrix"](adjacent)
    print(degrees(adjacent))
    print(undirected_edges(adjacent))
    print(from_matrix(matrix))
