from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))
Node = demo["Node"]
tree = demo["sample_tree"]()
for name, expected in (
    ("preorder", list("ABDECF")),
    ("inorder", list("DBEACF")),
    ("postorder", list("DEBFCA")),
    ("level_order", list("ABCDEF")),
):
    traverse = demo[name]
    assert traverse(None) == []
    assert traverse(Node("X")) == ["X"]
    assert traverse(tree) == expected

count_leaves = practice["count_leaves"]
levels = practice["levels"]
preorder_with_stack = practice["preorder_with_stack"]
assert count_leaves(None) == 0 and count_leaves(tree) == 3
assert levels(None) == [] and levels(tree) == [list("A"), list("BC"), list("DEF")]
assert preorder_with_stack(None) == [] and preorder_with_stack(tree) == list("ABDECF")

chain = Node("X", right=Node("X", right=Node("Y")))
assert demo["inorder"](chain) == ["X", "X", "Y"]
assert demo["postorder"](chain) == ["Y", "X", "X"]
assert preorder_with_stack(chain) == ["X", "X", "Y"]
assert levels(chain) == [["X"], ["X"], ["Y"]] and count_leaves(chain) == 1
print("경계 검사 통과")
