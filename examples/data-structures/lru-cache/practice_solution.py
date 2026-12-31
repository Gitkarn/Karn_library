from pathlib import Path
from runpy import run_path


LRUCache = run_path(str(Path(__file__).with_name("demo.py")))["LRUCache"]


class PracticeCache(LRUCache):
    def keys_oldest_first(self):
        keys = []
        node = self._root.next
        while node is not self._root:
            keys.append(node.key)
            node = node.next
        return keys

    def peek(self, key):
        return self._nodes[key].value

    def discard(self, key):
        node = self._nodes.pop(key, None)
        if node is None:
            return False
        self._unlink(node)
        return True


if __name__ == "__main__":
    cache = PracticeCache(2)
    cache.put("a", 10)
    cache.put("b", 20)
    print(cache.keys_oldest_first())
    print(cache.peek("a"))
    print(cache.keys_oldest_first())
    print(cache.discard("a"), cache.discard("a"))
    print(cache.keys_oldest_first())
