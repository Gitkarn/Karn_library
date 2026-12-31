from pathlib import Path
from runpy import run_path

folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

push = practice["push_front"]
pop = practice["pop_front"]
remove = practice["remove_first"]
as_list = demo["as_list"]

assert remove(None, "A") is None and as_list(None) == []
try:
    pop(None)
except IndexError:
    pass
else:
    raise AssertionError("empty list was accepted")
assert pop(push(None, None)) == (None, None)
assert remove(push(None, "A"), "A") is None

head = push(push(push(push(None, "C"), "B"), "B"), "A")
assert remove(head, "missing") is head
assert remove(head, "B") is head
assert as_list(head) == ["A", "B", "C"]
assert remove(head, "C") is head and as_list(head) == ["A", "B"]
assert as_list(remove(head, "A")) == ["B"]
print("경계 검사 통과")
