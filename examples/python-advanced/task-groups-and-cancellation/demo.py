import asyncio
from io import StringIO


async def read_and_wait(ready, trace):
    with StringIO("제목") as document:
        ready.set()
        try:
            await asyncio.Event().wait()
        finally:
            trace.append(document.read())
    trace.append("읽기 완료")


async def reject(ready):
    await ready.wait()
    raise ValueError("검사 설정 오류")


async def inspect_batch():
    ready, trace = asyncio.Event(), []
    try:
        async with asyncio.TaskGroup() as group:
            reader = group.create_task(read_and_wait(ready, trace))
            group.create_task(reject(ready))
    except* ValueError as errors:
        assert len(errors.exceptions) == 1
        assert trace == ["제목"] and reader.cancelled()
        print("읽기 작업 취소 및 정리")
        print(errors.exceptions[0])


if __name__ == "__main__":
    asyncio.run(inspect_batch())
