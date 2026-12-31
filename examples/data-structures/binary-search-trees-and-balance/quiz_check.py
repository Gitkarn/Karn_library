from pathlib import Path
from runpy import run_path


folder = Path(__file__).parent
demo = run_path(str(folder / "demo.py"))
practice = run_path(str(folder / "practice_solution.py"))
BinarySearchTree = demo["BinarySearchTree"]
Node = demo["Node"]
height = demo["height"]
sorted_keys = practice["sorted_keys"]
keys_in_range = practice["keys_in_range"]
build_balanced = practice["build_balanced"]

tree = BinarySearchTree()
assert height(tree.root) == -1 and not tree.contains(4)
assert sorted_keys(tree.root) == [] and keys_in_range(tree.root, 0, 10) == []
assert build_balanced([], Node) is None
assert tree.insert(4) and height(tree.root) == 0
assert not tree.insert(4)
for key in (2, 6, 1, 3, 5, 7):
    assert tree.insert(key)
assert tree.contains(1) and tree.contains(7) and not tree.contains(8)
assert height(tree.root) == 2 and sorted_keys(tree.root) == list(range(1, 8))
assert keys_in_range(tree.root, 3, 6) == [3, 4, 5]
assert keys_in_range(tree.root, 4, 4) == keys_in_range(tree.root, 6, 2) == []
assert keys_in_range(tree.root, 8, 10) == []

chain = BinarySearchTree()
for key in range(1, 1201):
    chain.insert(key)
assert height(chain.root) == 1199 and chain.contains(1200)
assert sorted_keys(chain.root) == list(range(1, 1201))

for size in (1, 2, 6, 7, 8):
    keys = list(range(size))
    root = build_balanced(keys, Node)
    assert sorted_keys(root) == keys and height(root) == size.bit_length() - 1
print("경계 검사 통과")
