from heapq import heapify
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
WorkQueue = run_path(str(folder / "demo.py"))["WorkQueue"]
practice = run_path(str(folder / "practice_solution.py"))
is_min_heap = practice["is_min_heap"]
pop_min = practice["pop_min"]
smallest = practice["smallest"]

queue = WorkQueue()
tasks = [{"name": name} for name in ("A", "B", "C", "D")]
for priority, task in zip((2, 2, 1, 2), tasks):
    queue.add(priority, task)
    assert is_min_heap(queue.heap)
for index in (2, 0, 1, 3):
    assert queue.take()[1] is tasks[index]
    assert is_min_heap(queue.heap)

for operation, args in ((queue.take, ()), (pop_min, ([],))):
    try:
        operation(*args)
    except IndexError:
        pass
    else:
        raise AssertionError("empty heap was accepted")

assert is_min_heap([])
assert not is_min_heap([1, 4, 2, 3])
for values in ([5], [1, 4, 2, 5], [4, -2, 1, 3, -2, 0, 8]):
    heap = values[:]
    heapify(heap)
    for expected in sorted(values):
        assert pop_min(heap) == expected
        assert is_min_heap(heap)
    assert heap == []

values = [3, 1, 1]
assert smallest(values, 0) == []
assert smallest([], 2) == []
assert smallest(values, 2) == [1, 1]
assert smallest(values, 10) == [1, 1, 3] and values == [3, 1, 1]
print("경계 검사 통과")
