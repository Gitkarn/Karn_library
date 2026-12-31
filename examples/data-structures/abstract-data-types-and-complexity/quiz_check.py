from pathlib import Path
from runpy import run_path

folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))

scan = demo["scan"]
assert scan([], 7) == (False, 0)
assert scan([7], 7) == (True, 1)
assert scan([7, 2, 7, 5], 7) == (True, 1)
assert scan([7, 2, 7, 5], 5) == (True, 4)
assert scan([7, 2, 7, 5], 9) == (False, 4)
assert practice["first_index"]([], 4) is None
assert practice["first_index"]([4, 9, 4], 4) == 0
assert practice["first_index"]([9], 4) is None
assert practice["count_matches"]([], 4) == 0
assert practice["count_matches"]([4, 9, 4], 4) == 2
assert [practice["pair_count"](n) for n in (0, 1, 2, 5)] == [0, 0, 1, 10]
print("경계 검사 통과")
