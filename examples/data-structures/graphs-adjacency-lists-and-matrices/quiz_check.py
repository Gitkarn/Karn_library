from itertools import combinations
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))
make_adjacency_lists = demo["make_adjacency_lists"]
to_matrix = demo["to_matrix"]
degrees = practice["degrees"]
undirected_edges = practice["undirected_edges"]
from_matrix = practice["from_matrix"]

for size, edges in (
    (0, []),
    (1, []),
    (4, [(2, 0), (0, 1)]),
    (5, list(combinations(range(5), 2))),
):
    adjacent = make_adjacency_lists(size, edges)
    matrix = to_matrix(adjacent)
    assert len(matrix) == size and all(len(row) == size for row in matrix)
    assert all(not matrix[u][u] for u in range(size))
    assert all(matrix[u][v] == matrix[v][u] for u in range(size) for v in range(size))
    assert all((v in adjacent[u]) == matrix[u][v] for u in range(size) for v in range(size))
    assert sum(degrees(adjacent)) == 2 * len(edges)
    assert set(undirected_edges(adjacent)) == {tuple(sorted(edge)) for edge in edges}
    assert from_matrix(matrix) == [sorted(row) for row in adjacent]

assert degrees(make_adjacency_lists(1, [])) == [0]
for size, edges in (
    (-1, []), (0, [(0, 1)]), (2, [(-1, 1)]), (2, [(0, 2)]),
    (2, [(0, 0)]), (2, [(0, 1), (0, 1)]), (2, [(0, 1), (1, 0)]),
):
    try:
        make_adjacency_lists(size, edges)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid graph was accepted")
print("경계 검사 통과")
