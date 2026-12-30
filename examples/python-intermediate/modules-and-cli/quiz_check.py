from pathlib import Path
import subprocess
import sys


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-E", "-s", "-B", "-X", "utf8", *args],
        cwd=Path(__file__).resolve().parent,
        capture_output=True,
        encoding="utf-8",
        timeout=3,
    )


# import는 순수 함수만 노출하고 argv를 파싱하거나 출력하지 않는다.
result = run("-c", "import demo; assert demo.is_too_wide('abcd', 3)", "--unknown")
assert (result.returncode, result.stdout, result.stderr) == (0, "", "")

# -m도 진입점을 호출하고 정확히 한도인 문자열은 통과한다.
result = run("-m", "demo", "abcd", "--max-width", "4")
assert (result.returncode, result.stdout, result.stderr) == (0, "통과\n", "")
result = run("demo.py", "abcd", "--max-width", "3")
assert (result.returncode, result.stdout, result.stderr) == (0, "한도 초과\n", "")

# parse_args([])는 프로세스 인자 대신 빈 목록을 사용한다.
result = run("-c", "import demo; raise SystemExit(demo.main([]))", "--unknown")
assert (result.returncode, result.stdout, result.stderr) == (0, "통과\n", "")

result = run("-m", "demo", "--max-width", "0")
assert result.returncode == 2 and not result.stdout
assert "양의 정수가 필요합니다" in result.stderr

result = run("practice_solution.py", "  두  단어 ", "--label")
assert (result.returncode, result.stdout, result.stderr) == (0, "단어 수: 2\n", "")
result = run("-c", "import practice_solution; assert practice_solution.count_words('  ') == 0")
assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
print("모듈 경계 확인")
