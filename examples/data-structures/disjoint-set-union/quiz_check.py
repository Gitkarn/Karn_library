from itertools import product
from pathlib import Path
from random import Random
from runpy import run_path


folder = Path(__file__).parent
DisjointSet = run_path(str(folder / "demo.py"))["DisjointSet"]
practice = run_path(str(folder / "practice_solution.py"))

groups = DisjointSet(5)
for edge in [(0, 1), (2, 3), (0, 2)]:
    assert groups.union(*edge)
assert groups.parent == [0, 0, 0, 2, 4]
assert groups.find(3) == 0 and groups.parent[3] == 0
assert not groups.union(3, 1) and groups.count == 2 and groups.size(3) == 4
assert not groups.union(4, 4)
assert groups.union(4, 3) and groups.find(4) == 0

groups_with_larger_root = DisjointSet(3)
assert groups_with_larger_root.union(2, 1)
assert groups_with_larger_root.union(0, 2)
assert groups_with_larger_root.find(0) == 2

empty = DisjointSet(0)
assert empty.count == 0 and practice["component_sizes"](empty) == []
for action, error in (
    (lambda: DisjointSet(-1), ValueError),
    (lambda: empty.find(0), IndexError),
    (lambda: groups.union(0, -1), IndexError),
    (lambda: groups.same(5, 0), IndexError),
):
    try:
        action()
    except error:
        pass
    else:
        raise AssertionError("invalid item or size was accepted")

# 느린 참조 모델은 집합 전체의 소속 번호를 매번 다시 쓴다.
random = Random(13)
for n in range(1, 11):
    groups = DisjointSet(n)
    labels = list(range(n))
    assert groups.count == n
    for _ in range(50):
        left, right = random.randrange(n), random.randrange(n)
        old, new = labels[right], labels[left]
        assert groups.union(left, right) == (old != new)
        labels = [new if label == old else label for label in labels]
        assert groups.count == len(set(labels))
        assert all(groups.same(a, b) == (labels[a] == labels[b])
                   for a, b in product(range(n), repeat=2))
        assert all(groups.size(a) == labels.count(labels[a]) for a in range(n))
        assert practice["component_sizes"](groups) == sorted(
            labels.count(label) for label in set(labels)
        )

edges = [(0, 1), (2, 3), (1, 2), (3, 0), (2, 2)]
assert practice["redundant_edges"](5, edges) == [(3, 0), (2, 2)]
assert practice["redundant_edges"](0, []) == []
assert practice["first_join"](5, edges, 0, 3) == 3
assert practice["first_join"](5, edges, 0, 0) == 0
assert practice["first_join"](5, edges, 0, 4) is None
print("경계 검사 통과")
