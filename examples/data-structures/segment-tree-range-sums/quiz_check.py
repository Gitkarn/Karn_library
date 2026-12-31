from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
SegmentTree = run_path(str(folder / "demo.py"))["SegmentTree"]
practice = run_path(str(folder / "practice_solution.py"))


def check_sums(tree, values):
    for start in range(len(values) + 1):
        for stop in range(start, len(values) + 1):
            assert tree.range_sum(start, stop) == sum(values[start:stop])
    assert tree.tree[tree.base + tree.n:] == [0] * (tree.base - tree.n)


for n in range(12):
    values = [2 * i - n for i in range(n)]
    tree = SegmentTree(values)
    check_sums(tree, values)
    for index in reversed(range(n)):
        values[index] = -3 * index
        tree.set(index, values[index])
        check_sums(tree, values)

tree = SegmentTree([2, -1, 3, 5, 4])
assert tree.base == 8 and tree.range_sum(1, 5) == 11
tree.set(3, -2)
assert tree.range_sum(1, 5) == 4
assert practice["prefix_sum"](tree, 0) == 0
assert practice["prefix_sum"](tree, 5) == 6
practice["add_at"](tree, 4, -6)
check_sums(tree, [2, -1, 3, -2, -2])
assert practice["window_sums"](tree, 1) == [2, -1, 3, -2, -2]
assert practice["window_sums"](tree, 2) == [1, 2, 1, -4]
assert practice["window_sums"](tree, 5) == [0]

for action, error in (
    (lambda: tree.set(-1, 3), IndexError),
    (lambda: tree.set(5, 3), IndexError),
    (lambda: SegmentTree([]).set(0, 3), IndexError),
    (lambda: tree.range_sum(-1, 3), IndexError),
    (lambda: tree.range_sum(2, 1), IndexError),
    (lambda: tree.range_sum(5, 6), IndexError),
    (lambda: practice["window_sums"](tree, 0), ValueError),
    (lambda: practice["window_sums"](tree, 6), ValueError),
    (lambda: practice["window_sums"](SegmentTree([]), 1), ValueError),
):
    try:
        action()
    except error:
        pass
    else:
        raise AssertionError("invalid range, index, or width was accepted")
print("경계 검사 통과")
