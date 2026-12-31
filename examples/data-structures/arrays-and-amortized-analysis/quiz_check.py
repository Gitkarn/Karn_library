from pathlib import Path
from runpy import run_path

folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

array = demo["DoublingArray"]()
assert array.size == 0 and len(array.slots) == 1
assert [array.append(value) for value in (7, None, 8, 9, 10)] == [0, 1, 2, 0, 4]
assert array.slots[:array.size] == [7, None, 8, 9, 10]
assert len(array.slots) == 8

read = practice["read_slot"]
insert = practice["insert_slot"]
slots = [None, None]
size = insert(slots, 0, 0, None)
size = insert(slots, size, 0, 7)
assert size == 2 and slots == [7, None] and read(slots, size, 1) is None
for size, index in [(0, 0), (1, 1), (2, -1)]:
    try:
        read(slots, size, index)
    except IndexError:
        pass
    else:
        raise AssertionError("invalid logical index was accepted")
try:
    insert(slots, 2, 2, 9)
except OverflowError:
    assert slots == [7, None]
else:
    raise AssertionError("insertion into full buffer was accepted")
assert [practice["copied_after"](n) for n in (0, 1, 4, 5)] == [0, 0, 3, 7]
print("경계 검사 통과")
