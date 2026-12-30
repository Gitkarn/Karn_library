import asyncio
from io import StringIO
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent
read_and_wait = run_path(str(HERE / "demo.py"))["read_and_wait"]


async def fail_when_ready(ready):
    await ready.wait()
    raise ValueError("잘못된 설정")


async def main():
    # Q1, Q2: 그룹이 실패를 모으고 형제 작업의 정리를 기다린다.
    ready, trace = asyncio.Event(), []
    try:
        async with asyncio.TaskGroup() as group:
            reader = group.create_task(read_and_wait(ready, trace))
            group.create_task(fail_when_ready(ready))
    except* ValueError as errors:
        assert [str(error) for error in errors.exceptions] == ["잘못된 설정"]
        assert reader.cancelled() and trace == ["제목"]
    else:
        raise AssertionError("그룹 실패가 전달되지 않았습니다")

    # Q3: 직접 취소한 작업을 기다리면 취소가 호출자에게 전달된다.
    ready, trace = asyncio.Event(), []
    reader = asyncio.create_task(read_and_wait(ready, trace))
    await ready.wait()
    reader.cancel()
    try:
        await reader
    except asyncio.CancelledError:
        assert trace == ["제목"] and reader.cancelled()
    else:
        raise AssertionError("취소가 전달되지 않았습니다")

    # Q4: 제한 안의 취소는 경계 밖에서 TimeoutError로 바뀐다.
    loop = asyncio.get_running_loop()
    try:
        async with asyncio.timeout_at(loop.time() - 1) as deadline:
            await asyncio.Event().wait()
    except TimeoutError:
        assert deadline.expired()
    else:
        raise AssertionError("기한이 만료되지 않았습니다")

    # Q5: 만료를 처리한 호출자는 새 작업 그룹에서 계속할 수 있다.
    batch = run_path(str(HERE / "practice_solution.py"))["inspect_batch"]
    document = StringIO("제목\n")
    assert await batch([document], 2) == [[]] and document.closed


if __name__ == "__main__":
    asyncio.run(main())
    print("퀴즈 확인 완료")
