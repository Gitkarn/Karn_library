from collections import deque
from pathlib import Path
from runpy import run_path


def count_leaves(root):
    if root is None:
        return 0
    if root.left is None and root.right is None:
        return 1
    return count_leaves(root.left) + count_leaves(root.right)


def levels(root):
    if root is None:
        return []
    queue = deque([root])
    result = []
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.value)
            for child in (node.left, node.right):
                if child is not None:
                    queue.append(child)
        result.append(level)
    return result


def preorder_with_stack(root):
    if root is None:
        return []
    stack = [root]
    result = []
    while stack:
        node = stack.pop()
        result.append(node.value)
        for child in (node.right, node.left):
            if child is not None:
                stack.append(child)
    return result


if __name__ == "__main__":
    demo = run_path(str(Path(__file__).with_name("demo.py")))
    tree = demo["sample_tree"]()
    print(count_leaves(tree))
    print(levels(tree))
    print(preorder_with_stack(tree))
