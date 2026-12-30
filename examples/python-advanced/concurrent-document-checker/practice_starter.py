def outcome(command, data):
    # 실습 1. 자식 프로세스의 상태와 두 출력 스트림을 얻는다.
    raise NotImplementedError


def verify_contract(sequential, concurrent, argv, data):
    # 실습 2. 같은 입력에서 세 결과를 비교한다.
    raise NotImplementedError


def benchmark(sequential, concurrent, argv):
    # 실습 3. 결과를 검증하고 두 구현을 번갈아 측정한다.
    raise NotImplementedError


if __name__ == "__main__":
    print("실습 1~3의 함수를 채우세요.")
