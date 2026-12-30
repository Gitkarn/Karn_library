class Width:
    def __set_name__(self, owner, name):
        # 1. 공개 이름과 별개인 저장 키를 준비하세요.
        pass

    def __get__(self, instance, owner=None):
        # 1. 클래스 접근과 인스턴스 접근을 구분하세요.
        pass

    def __set__(self, instance, value):
        # 2. 양의 정수(단, bool 제외)만 검증 후 저장하세요.
        pass


class Rule:
    max_width = Width()


def describe(rule):
    # 3. 너비를 읽기 전에 잘못된 입력을 복구해 보세요.
    return f"한도 {rule.max_width}"
