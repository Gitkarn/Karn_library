import cProfile
from pathlib import Path
import pstats
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


def baseline(documents, max_width):
    # 1. 순서와 문서 이름을 유지해 각 본문의 줄 규칙을 적용하세요.
    pass


def reuse_results(documents, max_width):
    # 2. 이번 호출에서만 본문별 검사 결과를 재사용하세요.
    pass


def profile_report(scan, documents, max_width):
    # 3. cProfile에서 결과와 Stats를 받고 두 구현의 결과부터 확인하세요.
    pass
