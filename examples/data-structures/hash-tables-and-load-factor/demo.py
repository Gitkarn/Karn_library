class ChainTable:
    # 정수 키만 받는 체이닝 학습 모델이다.
    def __init__(self):
        self.buckets = [[] for _ in range(4)]
        self.size = 0

    def put(self, key, value):
        bucket = self.buckets[key % len(self.buckets)]
        for index, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket[index] = (key, value)
                return

        bucket.append((key, value))
        self.size += 1
        if 4 * self.size > 3 * len(self.buckets):
            self._grow()

    def _grow(self):
        grown = [[] for _ in range(2 * len(self.buckets))]
        for bucket in self.buckets:
            for key, value in bucket:
                grown[key % len(grown)].append((key, value))
        self.buckets = grown

    def get(self, key):
        for stored_key, value in self.buckets[key % len(self.buckets)]:
            if stored_key == key:
                return value
        raise KeyError(key)


if __name__ == "__main__":
    table = ChainTable()
    for key in (1, 5, 2):
        table.put(key, str(key))
    print(len(table.buckets), table.buckets[1])
    table.put(5, "updated")
    print(table.size, table.get(5))
    table.put(3, "3")
    print(len(table.buckets), table.buckets[1], table.buckets[5])
