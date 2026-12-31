from pathlib import Path
from runpy import run_path


DisjointSet = run_path(str(Path(__file__).with_name("demo.py")))["DisjointSet"]


def component_sizes(groups):
    roots = (item for item, parent in enumerate(groups.parent) if item == parent)
    return sorted(groups.size(root) for root in roots)


def redundant_edges(n, edges):
    groups = DisjointSet(n)
    return [(left, right) for left, right in edges if not groups.union(left, right)]


def first_join(n, edges, left, right):
    groups = DisjointSet(n)
    if groups.same(left, right):
        return 0
    for step, (source, target) in enumerate(edges, start=1):
        groups.union(source, target)
        if groups.same(left, right):
            return step
    return None


if __name__ == "__main__":
    edges = [(0, 1), (2, 3), (1, 2), (3, 0), (2, 2)]
    groups = DisjointSet(5)
    for edge in edges:
        groups.union(*edge)
    print(component_sizes(groups))
    print(redundant_edges(5, edges))
    print(first_join(5, edges, 0, 3), first_join(5, edges, 0, 4))
