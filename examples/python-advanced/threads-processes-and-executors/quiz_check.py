from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from os import getpid
from pickle import dumps
from threading import get_ident


def reject():
    raise ValueError("검사 오류")


def main():
    # Q1: 스레드는 프로세스 ID를 공유하지만 실행 스레드는 다르다.
    with ThreadPoolExecutor(max_workers=1) as pool:
        assert pool.submit(getpid).result() == getpid()
        assert pool.submit(get_ident).result() != get_ident()

    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        # Q2: 별도 프로세스가 호출을 수행한다.
        assert pool.submit(getpid).result() != getpid()

        # Q3: 최상위 함수 호출에서 생긴 예외는 result에서 받는다.
        try:
            pool.submit(reject).result()
        except ValueError as error:
            assert str(error) == "검사 오류"
        else:
            raise AssertionError("워커의 예외가 전달되지 않았습니다")

        # Q4: 일반 작업 예외를 처리한 뒤 같은 풀로 다시 작업한다.
        assert pool.submit(pow, 2, 5).result() == 32

    # Q5: 같은 형식으로 더 긴 텍스트를 보낼 때 직렬화 크기가 늘어난다.
    payload = ("제목\n", 2)
    assert len(dumps(payload, protocol=4)) < len(dumps((payload[0] * 100, 2), protocol=4))
    print("퀴즈 확인 완료")


if __name__ == "__main__":
    main()
