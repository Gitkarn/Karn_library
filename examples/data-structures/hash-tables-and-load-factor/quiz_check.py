from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
ChainTable = run_path(str(folder / "demo.py"))["ChainTable"]
practice = run_path(str(folder / "practice_solution.py"))

table = ChainTable()
for key, value in ((1, "A"), (5, None), (-3, "C")):
    table.put(key, value)
assert len(table.buckets[1]) == 3
assert table.get(5) is None
try:
    table.get(9)
except KeyError:
    pass
else:
    raise AssertionError("an absent colliding key was found")

table.put(5, "B")
assert (table.size, len(table.buckets), table.get(5)) == (3, 4, "B")
table.put(2, "D")
assert (table.size, len(table.buckets)) == (4, 8)
assert [table.get(key) for key in (1, 5, -3, 2)] == ["A", "B", "C", "D"]
assert [key for key, value in table.buckets[5]] == [5, -3]

for key in range(20, 40):
    table.put(key, key)
assert len(table.buckets) == 32
assert all(table.get(key) == key for key in range(20, 40))
assert sum(map(len, table.buckets)) == table.size == 24

counts, moves, find = (practice[name] for name in ("bucket_counts", "growth_moves", "probe_find"))
assert counts([1, 5, -3, 5], 4) == [0, 3, 0, 0]
assert counts([], 1) == [0]
assert [moves(n) for n in (0, 3, 4, 6, 7, 13)] == [0, 0, 4, 4, 11, 24]
deleted = object()
assert find([7, None, None, deleted], 7, deleted) == 0
assert find([None, 7, None, deleted], 7, deleted) is None
assert find([0, 1, 2, 3], 7, deleted) is None
assert find([deleted] * 4, 7, deleted) is None
print("경계 검사 통과")
