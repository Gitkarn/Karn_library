import argparse
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "python-intermediate/document-check-cli/doccheck.py"
SEQUENTIAL = [sys.executable, "-I", "-X", "utf8", str(BASE)]
CONCURRENT = [sys.executable, "-I", "-X", "utf8", str(HERE / "demo.py")]


def outcome(command, data=b""):
    result = subprocess.run(command, input=data, capture_output=True, timeout=10)
    return result.returncode, result.stdout, result.stderr


def verify_contract(sequential, concurrent, argv, data=b""):
    expected = outcome([*sequential, *argv], data)
    assert outcome([*concurrent, *argv], data) == expected
    return expected


def benchmark(sequential, concurrent, argv):
    expected = verify_contract(sequential, concurrent, argv)
    commands = [sequential, concurrent]
    samples = [[], []]
    for order in ((0, 1), (1, 0), (0, 1), (1, 0)):
        for index in order:
            started = perf_counter()
            result = outcome([*commands[index], *argv])
            samples[index].append(perf_counter() - started)
            assert result == expected
    return [median(times) for times in samples]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    concurrent = [*CONCURRENT, "--jobs", "3"]
    with TemporaryDirectory() as root:
        clean = Path(root) / "clean.md"
        marked = Path(root) / "marked.md"
        invalid = Path(root) / "invalid.md"
        missing = Path(root) / "missing.md"
        clean.write_bytes("제목\r\n본문\r\n".encode("utf-8"))
        marked.write_bytes("가나다 \u2028끝\t\n".encode("utf-8"))
        invalid.write_bytes(b"\xff")

        # 정상, 위반, 읽기/디코딩 오류가 섞인 입력, 오류 뒤 재실행.
        for argv, code in (
            ([clean, clean], 0),
            ([marked, clean, marked], 1),
            ([marked, missing, clean, invalid, marked], 2),
            ([clean, marked], 1),
        ):
            result = verify_contract(SEQUENTIAL, concurrent, ["--max-width", "3", *map(str, argv)])
            assert result[0] == code
        assert verify_contract(SEQUENTIAL, concurrent, [], b"ok\n")[0] == 0
        assert verify_contract(SEQUENTIAL, concurrent, [str(clean), "-"], b"end \n")[0] == 1
        for argv in (["-", "-"], ["--max-width", "0"]):
            code, stdout, stderr = verify_contract(CONCURRENT, concurrent, argv)
            old_code, old_stdout, old_stderr = outcome([*SEQUENTIAL, *argv])
            assert (code, stdout) == (old_code, old_stdout) == (2, b"")
            assert stderr.splitlines()[-1] == old_stderr.splitlines()[-1]
        for jobs in ("0", "-2", "bad"):
            code, stdout, stderr = outcome([*CONCURRENT, "--jobs", jobs, str(clean)])
            assert code == 2 and not stdout and b"--jobs" in stderr

        samples = benchmark(SEQUENTIAL, concurrent, [str(clean), str(marked)] * 64)
        assert len(samples) == 2 and all(seconds >= 0 for seconds in samples)
        if args.measure:
            for label, seconds in zip(("순차", "동시"), samples):
                print(f"{label}: 중앙값 {seconds:.6f}초")
    print("순차·동시 CLI의 출력과 종료 상태 일치 · 반복 측정 확인")


if __name__ == "__main__":
    main()
