class SegmentTree:
    def __init__(self, values):
        self.n = len(values)
        self.base = 1
        while self.base < self.n:
            self.base *= 2
        self.tree = [0] * (2 * self.base)
        self.tree[self.base:self.base + self.n] = values
        for node in range(self.base - 1, 0, -1):
            self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def set(self, index, value):
        if not 0 <= index < self.n:
            raise IndexError("index out of range")
        node = self.base + index
        self.tree[node] = value
        while node > 1:
            node //= 2
            self.tree[node] = self.tree[2 * node] + self.tree[2 * node + 1]

    def range_sum(self, start, stop):
        if not 0 <= start <= stop <= self.n:
            raise IndexError("invalid range")
        left, right = self.base + start, self.base + stop
        total = 0
        while left < right:
            if left % 2 == 1:
                total += self.tree[left]
                left += 1
            if right % 2 == 1:
                right -= 1
                total += self.tree[right]
            left //= 2
            right //= 2
        return total


if __name__ == "__main__":
    sums = SegmentTree([2, -1, 3, 5, 4])
    print("전체 합", sums.range_sum(0, 5))
    print("[1, 5)의 합", sums.range_sum(1, 5))
    print("빈 구간의 합", sums.range_sum(5, 5))
    sums.set(3, -2)
    print("갱신 후 [1, 5)의 합", sums.range_sum(1, 5))
