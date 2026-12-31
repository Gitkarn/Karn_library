from pathlib import Path
from runpy import run_path


DisjointSet = run_path(str(Path(__file__).with_name("demo.py")))["DisjointSet"]


def component_sizes(groups):
    # TODO: 루트에서만 집합 크기를 읽어 오름차순으로 반환한다.
    return []


def redundant_edges(n, edges):
    # TODO: 이미 연결된 두 원소를 잇는 쌍을 순서대로 모은다.
    return []


def first_join(n, edges, left, right):
    # TODO: 처음 연결된 시점을 세어 반환한다.
    return None


if __name__ == "__main__":
    edges = [(0, 1), (2, 3), (1, 2), (3, 0), (2, 2)]
    groups = DisjointSet(5)
    for edge in edges:
        groups.union(*edge)
    print(component_sizes(groups))
    print(redundant_edges(5, edges))
    print(first_join(5, edges, 0, 3), first_join(5, edges, 0, 4))
