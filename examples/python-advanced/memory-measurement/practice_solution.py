from functools import lru_cache
from pathlib import Path
from runpy import run_path


demo = run_path(str(Path(__file__).with_name("demo.py")))


def stream_count(source):
    return demo["count_characters"](source)


def new_cache(maxsize):
    return lru_cache(maxsize=maxsize)(demo["normalize"])


def measured_count(operation):
    return demo["measure_memory"](operation, compare=True)


def main():
    sample = [" A ", "ß ", " A ", "ß "]
    assert stream_count(iter(sample)) == 6

    cached = new_cache(2)
    assert demo["count_characters"](iter(sample), cached) == 6
    assert cached.cache_info().hits == 2
    # 캐시를 비운 후 같은 계산을 수행하면 콜드 상태부터 측정한다.
    cached.cache_clear()
    assert cached.cache_info().currsize == 0
    total, current, peak, changes = measured_count(
        lambda: demo["count_characters"](iter(sample), cached)
    )
    assert total == 6 and peak >= max(0, current)
    assert cached.cache_info().hits == 2 and changes is not None
    cached.cache_clear()
    print("스트리밍 집계 · 제한 캐시 · 독립 측정 확인")


if __name__ == "__main__":
    main()
