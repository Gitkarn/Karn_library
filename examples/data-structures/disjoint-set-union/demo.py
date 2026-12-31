class DisjointSet:
    def __init__(self, n):
        if n < 0:
            raise ValueError("size must be nonnegative")
        self.parent = list(range(n))
        self._size = [1] * n
        self.count = n

    def find(self, item):
        if not 0 <= item < len(self.parent):
            raise IndexError("item out of range")
        root = item
        while self.parent[root] != root:
            root = self.parent[root]

        while item != root:
            previous_parent = self.parent[item]
            self.parent[item] = root
            item = previous_parent
        return root

    def union(self, left, right):
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return False
        if self._size[left_root] < self._size[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self._size[left_root] += self._size[right_root]
        self.count -= 1
        return True

    def same(self, left, right):
        return self.find(left) == self.find(right)

    def size(self, item):
        return self._size[self.find(item)]


if __name__ == "__main__":
    groups = DisjointSet(5)
    for edge in [(0, 1), (2, 3), (0, 2)]:
        groups.union(*edge)
    print("압축 전", groups.parent)
    print("대표와 크기", groups.find(3), groups.size(3))
    print("압축 후", groups.parent)
    print("중복 합치기와 남은 집합 수", groups.union(3, 1), groups.count)
    print("3과 4가 같은 집합인가", groups.same(3, 4))
