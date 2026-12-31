from pathlib import Path
from runpy import run_path


SegmentTree = run_path(str(Path(__file__).with_name("demo.py")))["SegmentTree"]


def prefix_sum(tree, stop):
    return tree.range_sum(0, stop)


def add_at(tree, index, delta):
    previous = tree.range_sum(index, index + 1)
    tree.set(index, previous + delta)


def window_sums(tree, width):
    if not 1 <= width <= tree.n:
        raise ValueError("width out of range")
    return [tree.range_sum(i, i + width) for i in range(tree.n - width + 1)]


if __name__ == "__main__":
    sums = SegmentTree([2, -1, 3, 5, 4])
    print(prefix_sum(sums, 3))
    add_at(sums, 4, -6)
    print(prefix_sum(sums, 5))
    print(window_sums(sums, 2))
