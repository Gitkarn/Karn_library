from pathlib import Path
from runpy import run_path
from timeit import Timer


HERE = Path(__file__).resolve().parent
verify_equivalence = run_path(str(HERE / "demo.py"))["verify_equivalence"]
solution = run_path(str(HERE / "practice_solution.py"))
baseline = solution["baseline"]
reuse_results = solution["reuse_results"]
profile_report = solution["profile_report"]
count_inspections = solution["count_inspections"]
check_lines = solution["check_lines"]


def main():
    # Q1: 합계가 같아도 순서가 바뀐 보고서는 비교 대상에서 탈락한다.
    try:
        verify_equivalence(lambda: ["first", "second"], lambda: ["second", "first"])
    except ValueError:
        pass
    else:
        raise AssertionError("서로 다른 결과를 받아들였습니다")

    documents = (("first.md", "제목 \n"), ("empty.md", ""), ("copy.md", "제목 \n"))

    # Q2: 비교 조건을 맞추고, 시간 대신 반복 횟수와 호출 횟수를 확인한다.
    calls = []

    def measure():
        calls.append(reuse_results(documents, 2))

    samples = Timer(measure).repeat(repeat=3, number=4)
    assert len(samples) == 3 and len(calls) == 12

    # Q3: cProfile은 실행 결과와 함수별 호출 정보를 함께 얻을 수 있다.
    first, before = profile_report(baseline, documents, 2)
    second, after = profile_report(reuse_results, documents, 2)
    assert first == second and all(report == first for report in calls)

    # Q4: 중복 본문에서 가설을 지지하는 호출 수 감소를 확인한다.
    assert 0 < count_inspections(after, check_lines) < count_inspections(before, check_lines)

    # Q5: 너비를 변경하면 새 검사에 적용돼야 한다.
    wider = verify_equivalence(lambda: baseline(documents, 3), lambda: reuse_results(documents, 3))
    assert wider != first and len(wider[0][1]) == 1
    print("퀴즈 확인 완료")


if __name__ == "__main__":
    main()
