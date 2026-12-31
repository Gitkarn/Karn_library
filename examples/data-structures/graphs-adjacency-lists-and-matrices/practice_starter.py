from pathlib import Path
from runpy import run_path


def degrees(adjacent):
    # TODO: 정점 번호 순서대로 차수를 반환한다.
    return []


def undirected_edges(adjacent):
    # TODO: 시작 번호가 끝 번호보다 작은 간선만 반환한다.
    return []


def from_matrix(matrix):
    # TODO: 각 행의 True 열을 오름차순으로 수집한다.
    return []


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    adjacent = demo["make_adjacency_lists"](4, [(0, 1), (0, 2), (1, 2)])
    matrix = demo["to_matrix"](adjacent)
    print(degrees(adjacent))
    print(undirected_edges(adjacent))
    print(from_matrix(matrix))
