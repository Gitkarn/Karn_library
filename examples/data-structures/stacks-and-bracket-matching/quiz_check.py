from pathlib import Path
from runpy import run_path

folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

balanced = demo["balanced"]
for text in ("", "abc", "([]{})", "()[]{}", "a(b[c]{d})"):
    assert balanced(text), text
for text in (")", "([)]", "[)", "((", "())", "(()"):
    assert not balanced(text), text

peek = practice["peek"]
stack = [None]
assert peek(stack) is None and stack == [None]
try:
    peek([])
except IndexError:
    pass
else:
    raise AssertionError("empty stack was accepted")
depth = practice["paren_depth"]
assert [depth(text) for text in ("", "(()())", "())", "(", "([)]")] == [0, 2, None, None, 1]
error = practice["first_error"]
assert [error(text) for text in ("", "([)]", ")", "가(()", "a([{")] == [None, 2, 0, 1, 1]
print("경계 검사 통과")
