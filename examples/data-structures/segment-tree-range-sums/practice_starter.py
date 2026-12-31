from pathlib import Path
from runpy import run_path


SegmentTree = run_path(str(Path(__file__).with_name("demo.py")))["SegmentTree"]


def prefix_sum(tree, stop):
    # TODO: 인덱스 0부터 stop 직전까지의 합을 구한다.
    return 0


def add_at(tree, index, delta):
    # TODO: 길이 1인 구간으로 현재 값을 읽고 델타를 더해 갱신한다.
    pass


def window_sums(tree, width):
    # TODO: 폭을 검사하고 가능한 시작점마다 구간 합을 구한다.
    return []


if __name__ == "__main__":
    sums = SegmentTree([2, -1, 3, 5, 4])
    print(prefix_sum(sums, 3))
    add_at(sums, 4, -6)
    print(prefix_sum(sums, 5))
    print(window_sums(sums, 2))
