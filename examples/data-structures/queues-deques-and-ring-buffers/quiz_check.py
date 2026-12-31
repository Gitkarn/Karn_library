from collections import deque
from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
RingQueue = run_path(str(folder / "demo.py"))["RingQueue"]
practice = run_path(str(folder / "practice_solution.py"))


def expect_error(error, operation, *args):
    try:
        operation(*args)
    except error:
        return
    raise AssertionError(f"{error.__name__} expected")


for capacity in (0, -1):
    expect_error(ValueError, RingQueue, capacity)

for capacity in (1, 3, 5):
    queue = RingQueue(capacity)
    reference = deque()
    expect_error(IndexError, queue.pop)
    for value in range(4 * capacity):
        if len(reference) == capacity:
            before = (queue.slots[:], queue.head, queue.size)
            expect_error(OverflowError, queue.push, "overflow")
            assert (queue.slots, queue.head, queue.size) == before
            assert queue.pop() == reference.popleft()
        item = None if value == 0 else value
        queue.push(item)
        reference.append(item)
        assert practice["ring_values"](queue.slots, queue.head, queue.size) == list(reference)
    while reference:
        assert queue.pop() == reference.popleft()
    assert queue.size == 0 and queue.slots == [None] * capacity
    expect_error(IndexError, queue.pop)
    queue.push(None)
    assert queue.pop() is None

assert practice["keep_latest"]("ABCD", 2) == ["C", "D"]
assert practice["keep_latest"]("ABCD", 0) == []
assert practice["take_turns"]([], 3) == []
assert practice["take_turns"](["A"], 3) == ["A", "A", "A"]
assert practice["take_turns"](["A", "B"], 3) == ["A", "B", "A"]
print("경계 검사 통과")
