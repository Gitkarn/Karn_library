import asyncio
from pathlib import Path
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


async def read_file(path):
    # 1. Path.read_text를 실행기에 넘기고 UTF-8 결과를 기다리세요.
    pass


async def scan_files(paths, max_width):
    # 2. 읽기 오류를 문서별로 기록하고 나머지 경로를 처리하세요.
    # 3. 중급의 check_lines를 그대로 사용해 위반을 모으세요.
    pass
