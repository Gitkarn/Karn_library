from pathlib import Path
from runpy import run_path


def sorted_keys(root):
    result = []
    stack = []
    node = root
    while node is not None or stack:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        result.append(node.key)
        node = node.right
    return result


def keys_in_range(root, low, high):
    result = []

    def visit(node):
        if node is None:
            return
        if low < node.key:
            visit(node.left)
        if low <= node.key < high:
            result.append(node.key)
        if node.key < high:
            visit(node.right)

    if low < high:
        visit(root)
    return result


def build_balanced(keys, make_node):
    def build(start, stop):
        if start == stop:
            return None
        middle = (start + stop) // 2
        node = make_node(keys[middle])
        node.left = build(start, middle)
        node.right = build(middle + 1, stop)
        return node

    return build(0, len(keys))


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    tree = build_balanced([1, 2, 3, 4, 5, 6, 7], demo["Node"])
    print(sorted_keys(tree))
    print(keys_in_range(tree, 3, 6))
    print(demo["height"](tree))
