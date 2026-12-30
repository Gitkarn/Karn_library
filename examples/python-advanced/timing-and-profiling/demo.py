import argparse
from collections import Counter
from timeit import Timer


def repeated_scan(lines, names):
    return {name: lines.count(name) for name in names}


def one_pass(lines, names):
    counts = Counter(lines)
    return {name: counts[name] for name in names}


def verify_equivalence(baseline, candidate):
    expected = baseline()
    if candidate() != expected:
        raise ValueError("기준과 비교 대상의 결과가 다릅니다")
    return expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()

    names = tuple(f"제목 {i}" for i in range(30))
    lines = names * 40

    def baseline():
        return repeated_scan(lines, names)

    def candidate():
        return one_pass(lines, names)

    counts = verify_equivalence(baseline, candidate)
    assert set(counts.values()) == {40}
    print("같은 입력에서 제목 30개의 빈도 일치")

    if args.measure:
        for label, work in (("반복 순회", baseline), ("한 번 집계", candidate)):
            samples = Timer(work).repeat(repeat=5, number=50)
            print(f"{label}: 최솟값 {min(samples) / 50:.6g}초/회")


if __name__ == "__main__":
    main()
