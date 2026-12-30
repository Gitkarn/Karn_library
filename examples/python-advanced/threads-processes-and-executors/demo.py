from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from os import getpid
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import get_ident


def read_text(path):
    return getpid(), get_ident(), path.read_text(encoding="utf-8")


def count_squares(limit):
    return getpid(), sum(value * value for value in range(limit))


def main():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "guide.md"
        path.write_text("검사 대상\n", encoding="utf-8")
        with ThreadPoolExecutor(max_workers=1) as pool:
            pid, thread_id, text = pool.submit(read_text, path).result()
        assert pid == getpid() and thread_id != get_ident() and text == "검사 대상\n"

    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        pid, total = pool.submit(count_squares, 10).result()
    assert pid != getpid() and total == 285
    print("스레드: 같은 프로세스에서 파일 읽기")
    print("프로세스: 별도 프로세스의 제곱합", total)


if __name__ == "__main__":
    main()
