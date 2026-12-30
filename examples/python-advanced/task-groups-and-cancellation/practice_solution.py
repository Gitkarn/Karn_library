import asyncio
from io import StringIO
from pathlib import Path
from runpy import run_path


CLI = Path(__file__).resolve().parents[2] / "python-intermediate/document-check-cli/doccheck.py"
check_lines = run_path(str(CLI))["check_lines"]


async def inspect_document(document, ready, release, max_width):
    with document:
        ready.set()
        await release.wait()
        return list(check_lines(document.read().splitlines(), max_width=max_width))


async def inspect_batch(documents, max_width, *, expire=False):
    loop = asyncio.get_running_loop()
    ready = [asyncio.Event() for _ in documents]
    release = asyncio.Event()
    async with asyncio.timeout(None) as deadline:
        async with asyncio.TaskGroup() as group:
            tasks = [
                group.create_task(inspect_document(doc, signal, release, max_width))
                for doc, signal in zip(documents, ready, strict=True)
            ]
            for signal in ready:
                await signal.wait()
            if expire:
                deadline.reschedule(loop.time() - 1)
            else:
                release.set()
        return [task.result() for task in tasks]


async def main():
    documents = [StringIO("제목 \n"), StringIO("끝\n")]
    try:
        await inspect_batch(documents, 2, expire=True)
    except TimeoutError:
        assert all(doc.closed for doc in documents)
        print("시간 초과: 열린 문서 2개 닫힘")
    else:
        raise AssertionError("시간 초과가 전달되지 않았습니다")

    documents = [StringIO("제목 \n"), StringIO("끝\n")]
    first, second = await inspect_batch(documents, 2)
    assert [(item.line, item.message) for item in first] == [
        (1, "줄 끝 공백"),
        (1, "줄 길이 초과 (3 > 2)"),
    ]
    assert second == [] and all(doc.closed for doc in documents)
    print("다시 검사: 위반 2건")


if __name__ == "__main__":
    asyncio.run(main())
