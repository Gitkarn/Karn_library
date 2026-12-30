import asyncio
from pathlib import Path
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]
STOP = object()


async def inspect_path(path, max_width):
    # 1. UTF-8 읽기 오류는 문서 결과에 기록하고 나머지는 check_lines에 맡기세요.
    pass


async def consume(queue, results, inspect):
    # 2. 받은 항목의 처리·오류·종료 신호에 각각 task_done을 짝지으세요.
    pass


async def pipeline(paths, inspect, *, workers=2, max_pending=2):
    # 3. TaskGroup 안에서 큐가 제공하는 대기를 사용하고 정상일 때 작업자를 닫으세요.
    pass
