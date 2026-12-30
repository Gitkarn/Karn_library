from pathlib import Path
from runpy import run_path


demo = run_path(str(Path(__file__).with_name("demo.py")))
normalize = demo["normalize"]


def stream_count(source):
    # 실습 1. 정규화한 글자 수를 합산한다. 입력은 한 번만 순회한다.
    raise NotImplementedError


def new_cache(maxsize):
    # 실습 2. 입력 분포별로 재사용할 수 있는, 크기가 제한된 캐시를 만든다.
    raise NotImplementedError


def measured_count(operation):
    # 실습 3. 독립 추적 세션에서 구간의 할당과 스냅샷 차이를 관찰한다.
    raise NotImplementedError


if __name__ == "__main__":
    print("실습 1~3의 함수를 채우세요.")
