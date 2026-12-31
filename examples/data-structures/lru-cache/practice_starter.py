from pathlib import Path
from runpy import run_path


LRUCache = run_path(str(Path(__file__).with_name("demo.py")))["LRUCache"]


class PracticeCache(LRUCache):
    def keys_oldest_first(self):
        # TODO: 가장 오래된 키부터 모으고 센티널에서 멈춘다.
        return []


    def peek(self, key):
        # TODO: 값을 읽되 연결을 바꾸지 않는다.
        return None


    def discard(self, key):
        # TODO: 키가 있다면 맵과 리스트에서 같은 노드를 제거한다.
        return False


if __name__ == "__main__":
    cache = PracticeCache(2)
    cache.put("a", 10)
    cache.put("b", 20)
    print(cache.keys_oldest_first())
    print(cache.peek("a"))
    print(cache.keys_oldest_first())
    print(cache.discard("a"), cache.discard("a"))
    print(cache.keys_oldest_first())
