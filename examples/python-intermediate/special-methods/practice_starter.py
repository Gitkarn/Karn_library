class Finding:
    def __init__(self, path, line, code):
        self.path = path
        self.line = line
        self.code = code

    def __repr__(self):
        # 1. 클래스 이름과 세 값을 디버깅용 문자열로 표시하세요.
        return super().__repr__()

    def __eq__(self, other):
        # 2. 같은 타입에서 경로, 줄 번호, 규칙 코드로 비교하세요.
        return NotImplemented


def count_findings(findings):
    # 3. 세 값을 담은 튜플 키로 발생 횟수를 세세요.
    return {}
