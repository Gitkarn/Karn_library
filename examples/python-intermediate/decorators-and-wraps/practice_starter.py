from functools import wraps


def preserve(function):
    # 1. 메타데이터와 호출 결과를 전달하는 래퍼를 반환하세요.
    return function


def mark(label, events):
    # 2. 호출하기 직전에 label을 기록하는 데코레이터를 반환하세요.
    def decorate(function):
        return function

    return decorate


def audit(events):
    # 3. 호출 실패에도 종료를 기록하는 데코레이터를 반환하세요.
    def decorate(function):
        return function

    return decorate
