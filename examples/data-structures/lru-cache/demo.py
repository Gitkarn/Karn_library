class _Node:
    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        if capacity < 0:
            raise ValueError("capacity must be nonnegative")
        self._capacity = capacity
        self._nodes = {}
        self._root = _Node()
        self._root.prev = self._root.next = self._root

    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None

    def _append_recent(self, node):
        last = self._root.prev
        node.prev = last
        node.next = self._root
        last.next = node
        self._root.prev = node

    def _touch(self, node):
        self._unlink(node)
        self._append_recent(node)

    def get(self, key):
        node = self._nodes[key]
        self._touch(node)
        return node.value

    def put(self, key, value):
        if self._capacity == 0:
            return
        node = self._nodes.get(key)
        if node is not None:
            node.value = value
            self._touch(node)
            return

        node = _Node(key, value)
        self._nodes[key] = node
        self._append_recent(node)
        if len(self._nodes) > self._capacity:
            oldest = self._root.next
            del self._nodes[oldest.key]
            self._unlink(oldest)


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put("a", 10)
    cache.put("b", 20)
    print("a 조회", cache.get("a"))
    cache.put("c", 30)
    try:
        cache.get("b")
    except KeyError:
        print("b 퇴출")
    cache.put("a", 11)
    cache.put("d", 40)
    print("갱신한 a 조회", cache.get("a"))
    try:
        cache.get("c")
    except KeyError:
        print("c 퇴출")
