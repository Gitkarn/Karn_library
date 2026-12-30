from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from pickle import dumps
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"


def inspect_text(text, max_width):
    # 1. 워커 안에서 check_lines를 불러오고 단순 값으로 결과를 돌려주세요.
    pass


def inspect_batch(paths, max_width):
    # 2. 스레드로 읽고 문서별 오류를 모아 정상 텍스트만 spawn 풀에 전달하세요.
    pass


def main():
    # 3. 합성 문서 두 크기의 인자 묶음을 dumps로 비교하세요.
    pass


if __name__ == "__main__":
    main()
