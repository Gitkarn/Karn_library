from collections import deque
from dataclasses import dataclass


@dataclass
class Node:
    value: str
    left: "Node | None" = None
    right: "Node | None" = None


def preorder(root):
    result = []

    def visit(node):
        if node is None:
            return
        result.append(node.value)
        visit(node.left)
        visit(node.right)

    visit(root)
    return result


def inorder(root):
    result = []

    def visit(node):
        if node is None:
            return
        visit(node.left)
        result.append(node.value)
        visit(node.right)

    visit(root)
    return result


def postorder(root):
    result = []

    def visit(node):
        if node is None:
            return
        visit(node.left)
        visit(node.right)
        result.append(node.value)

    visit(root)
    return result


def level_order(root):
    if root is None:
        return []
    queue = deque([root])
    result = []
    while queue:
        node = queue.popleft()
        result.append(node.value)
        for child in (node.left, node.right):
            if child is not None:
                queue.append(child)
    return result


def sample_tree():
    return Node("A", Node("B", Node("D"), Node("E")), Node("C", right=Node("F")))


if __name__ == "__main__":
    tree = sample_tree()
    for traversal in (preorder, inorder, postorder, level_order):
        print(traversal.__name__, " ".join(traversal(tree)))
