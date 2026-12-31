from collections import deque
from dataclasses import dataclass


@dataclass
class Node:
    key: int
    left: "Node | None" = None
    right: "Node | None" = None


class BinarySearchTree:
    def __init__(self):
        self.root = None

    def contains(self, key):
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
            return True

        node = self.root
        while True:
            if key == node.key:
                return False
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    return True
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key)
                    return True
                node = node.right


def height(root):
    if root is None:
        return -1
    queue = deque([(root, 0)])
    while queue:
        node, depth = queue.popleft()
        for child in (node.left, node.right):
            if child is not None:
                queue.append((child, depth + 1))
    return depth


if __name__ == "__main__":
    balanced = BinarySearchTree()
    ascending = BinarySearchTree()
    for key in (4, 2, 6, 1, 3, 5, 7):
        balanced.insert(key)
    for key in range(1, 8):
        ascending.insert(key)
    print(height(balanced.root), height(ascending.root))
    print(balanced.contains(5), balanced.contains(8), balanced.insert(4))
