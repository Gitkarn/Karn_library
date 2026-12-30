class DocumentCheck:
    source = "file"

    def __init__(self, path):
        self.path = path
        # 1. 문서마다 독립적인 findings를 만드세요.

    def add(self, message):
        # 1. 현재 문서에 지적 사항을 기록하세요.
        pass

    @classmethod
    def for_preview(cls, stem):
        # 2. stem에 .md를 붙여 호출한 클래스의 인스턴스를 만드세요.
        pass

    @staticmethod
    def accepts_path(path):
        # 3. 이 실습에서는 소문자 .md 확장자만 허용합니다.
        pass


class PreviewCheck(DocumentCheck):
    source = "preview"
