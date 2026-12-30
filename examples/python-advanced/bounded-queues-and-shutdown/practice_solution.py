import asyncio
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]
STOP = object()


async def inspect_path(path, max_width):
    try:
        text = await asyncio.to_thread(path.read_text, encoding="utf-8")
    except UnicodeDecodeError:
        return path.name, [], "UTF-8 디코딩 실패"
    except OSError:
        return path.name, [], "파일 읽기 실패"
    findings = [(item.line, item.message) for item in check_lines(text.splitlines(), max_width=max_width)]
    return path.name, findings, None


async def consume(queue, results, inspect):
    while True:
        entry = await queue.get()
        try:
            if entry is STOP:
                return
            index, path = entry
            results[index] = await inspect(path)
        finally:
            queue.task_done()


async def pipeline(paths, inspect, *, workers=2, max_pending=2):
    if workers < 1 or max_pending < 1:
        raise ValueError("작업자 수와 큐 용량은 양수여야 합니다")
    queue = asyncio.Queue(maxsize=max_pending)
    results = {}
    count = 0
    async with asyncio.TaskGroup() as group:
        for _ in range(workers):
            group.create_task(consume(queue, results, inspect))
        async for path in paths:
            await queue.put((count, path))
            count += 1
        for _ in range(workers):
            await queue.put(STOP)
        await queue.join()
    return [results[index] for index in range(count)]


async def paths_from(paths):
    for path in paths:
        yield path


async def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        corrupt, good = root / "corrupt.md", root / "guide.md"
        corrupt.write_bytes(b"\xff")
        good.write_text("제목 \n", encoding="utf-8")

        async def inspect(path):
            return await inspect_path(path, 2)

        results = await pipeline(
            paths_from([root / "missing.md", corrupt, good]), inspect, max_pending=1
        )
    assert results == [
        ("missing.md", [], "파일 읽기 실패"),
        ("corrupt.md", [], "UTF-8 디코딩 실패"),
        ("guide.md", [(1, "줄 끝 공백"), (1, "줄 길이 초과 (3 > 2)")], None),
    ]
    print("입력 순서 보고: 읽기 오류 2건, 후속 문서 위반 2건")
    print("큐 처리와 작업자 종료 완료")


if __name__ == "__main__":
    asyncio.run(main())
