"""할당을 추적하는 실행과 경과 시간을 재는 실행을 분리한다."""

import argparse
from functools import lru_cache
from statistics import median
from time import perf_counter
import tracemalloc


def lines(count, distinct):
    for index in range(count):
        yield f"  Title {index % distinct}  "


def normalize(line):
    return line.strip().casefold()


def count_characters(source, transform=normalize):
    return sum(len(transform(line)) for line in source)


def measure_memory(operation, *, compare=False):
    if tracemalloc.is_tracing():
        raise RuntimeError("독립된 추적 세션이 필요합니다")
    tracemalloc.start()
    try:
        before = tracemalloc.take_snapshot() if compare else None
        baseline, _ = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        result = operation()
        current, peak = tracemalloc.get_traced_memory()
        changes = None
        if before is not None:
            changes = tracemalloc.take_snapshot().compare_to(before, "lineno")
        return result, current - baseline, peak - baseline, changes
    finally:
        tracemalloc.stop()


def compare_strategies(count, distinct):
    cached = lru_cache(maxsize=32)(normalize)

    def reuse():
        cached.cache_clear()
        return count_characters(lines(count, distinct), cached)

    variants = {
        "일괄": lambda: count_characters(list(lines(count, distinct))),
        "스트리밍": lambda: count_characters(lines(count, distinct)),
        "스트리밍과 캐시": reuse,
    }
    reference = variants["일괄"]()
    samples = {}
    for label, operation in variants.items():
        timings = []
        for _ in range(5):
            started = perf_counter()
            result = operation()
            timings.append(perf_counter() - started)
            assert result == reference
        result, current, peak, _ = measure_memory(operation)
        assert result == reference and peak >= max(0, current)
        samples[label] = (median(timings), current, peak)

    info = cached.cache_info()
    cached.cache_clear()
    return reference, samples, info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    for distinct in (8, 4096):
        _, samples, info = compare_strategies(4096, distinct)
        assert info.currsize <= 32
        assert info.hits == (4096 - 8 if distinct == 8 else 0)
        if args.measure:
            print(f"고유 입력 {distinct}개 · 캐시 적중 {info.hits}회")
            for label, (seconds, current, peak) in samples.items():
                print(f"{label}: 중앙값 {seconds:.6f}초, 현재 증분 {current}B, 최고 증분 {peak}B")
    print("세 구현의 집계 일치 · 입력 분포별 캐시 적중 확인")


if __name__ == "__main__":
    main()
