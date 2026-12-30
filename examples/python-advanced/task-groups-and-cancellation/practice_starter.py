import asyncio
from io import StringIO
from pathlib import Path
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


async def inspect_document(document, ready, release, max_width):
    # 1. 문서를 관리하면서 준비를 알리고 release 뒤 줄 규칙을 적용하세요.
    pass


async def inspect_batch(documents, max_width, *, expire=False):
    # 2. 시간 제한 안에 그룹을 만들고 모든 준비 신호 뒤 만료를 예약하세요.
    # 3. 정상 경로에서는 release를 열고 입력 순서로 결과를 돌려주세요.
    pass


async def main():
    # 시간 초과를 경계 밖에서 받은 뒤 새 문서로 정상 경로를 확인하세요.
    documents = [StringIO("제목 \n"), StringIO("끝\n")]
    await inspect_batch(documents, 2, expire=True)


if __name__ == "__main__":
    asyncio.run(main())
