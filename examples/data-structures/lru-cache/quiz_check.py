from collections import OrderedDict
from pathlib import Path
from random import Random
from runpy import run_path


PracticeCache = run_path(
    str(Path(__file__).with_name("practice_solution.py"))
)["PracticeCache"]


def expect_missing(read, key):
    try:
        read(key)
    except KeyError:
        pass
    else:
        raise AssertionError("missing key was found")


def check_cache(cache, expected):
    root = cache._root
    node = root.next
    keys = []
    for key, value in expected.items():
        assert node is not root and node is cache._nodes[key]
        assert node.key == key and node.value == value
        assert node.prev.next is node and node.next.prev is node
        keys.append(node.key)
        node = node.next
    assert node is root and root.prev.next is root and root.next.prev is root
    assert len(cache._nodes) == len(expected)
    assert cache.keys_oldest_first() == keys


cache = PracticeCache(2)
cache.put("a", 10)
cache.put("b", 20)
assert cache.get("a") == 10
cache.put("c", 30)
expect_missing(cache.get, "b")
cache.put("a", None)
check_cache(cache, {"c": 30, "a": None})
assert cache.peek("c") == 30
cache.put("d", 40)
expect_missing(cache.peek, "c")
check_cache(cache, {"a": None, "d": 40})
assert cache.discard("a") and not cache.discard("a")

empty = PracticeCache(0)
empty.put("a", 10)
expect_missing(empty.get, "a")
check_cache(empty, {})
single = PracticeCache(1)
single.put("a", 10)
single.put("a", 11)
check_cache(single, {"a": 11})
single.put(None, None)
expect_missing(single.get, "a")
assert single.get(None) is None
assert single.discard(None)
check_cache(single, {})

try:
    PracticeCache(-1)
except ValueError:
    pass
else:
    raise AssertionError("negative capacity was accepted")

# OrderedDict의 재배치와 양끝 삭제로 같은 정책을 독립적으로 검사한다.
random = Random(15)
for capacity in (0, 1, 2, 4):
    cache = PracticeCache(capacity)
    expected = OrderedDict()
    for _ in range(200):
        key = random.randrange(6)
        action = random.choice(("put", "get", "peek", "discard"))
        if action == "put":
            value = random.choice((None, -1, 1, 2))
            cache.put(key, value)
            expected[key] = value
            expected.move_to_end(key)
            if len(expected) > capacity:
                expected.popitem(last=False)
        elif action == "discard":
            assert cache.discard(key) == (key in expected)
            expected.pop(key, None)
        else:
            read = cache.get if action == "get" else cache.peek
            if key in expected:
                assert read(key) == expected[key]
                if action == "get":
                    expected.move_to_end(key)
            else:
                expect_missing(read, key)
        check_cache(cache, expected)
print("경계 검사 통과")
