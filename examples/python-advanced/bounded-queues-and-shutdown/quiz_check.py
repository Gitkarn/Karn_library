import asyncio
from contextlib import aclosing
from pathlib import Path
from runpy import run_path


solution = run_path(str(Path(__file__).with_name("practice_solution.py")))
pipeline = solution["pipeline"]
paths_from = solution["paths_from"]


async def consumer_error():
    third = asyncio.Event()
    closed = asyncio.Event()

    async def source():
        try:
            yield "first"
            yield "second"
            third.set()
            yield "third"
            raise AssertionError("가득 찬 큐를 지나 추가 입력을 요청했습니다")
        finally:
            closed.set()

    async def inspect(item):
        assert item == "first"
        await third.wait()
        raise RuntimeError("작업자 실패")

    # Q1, Q3: 첫 항목 처리 중 두 번째가 큐를 채우고 세 번째 put이 대기한다.
    async with aclosing(source()) as paths:
        try:
            await pipeline(paths, inspect, workers=1, max_pending=1)
        except* RuntimeError as errors:
            assert [str(error) for error in errors.exceptions] == ["작업자 실패"]
        else:
            raise AssertionError("작업자 오류가 전달되지 않았습니다")
    assert closed.is_set()


async def producer_error():
    started, cleaned = asyncio.Event(), asyncio.Event()

    async def inspect(item):
        started.set()
        try:
            await asyncio.Event().wait()
        finally:
            cleaned.set()

    async def source():
        yield "first"
        await started.wait()
        raise ValueError("입력 생산 실패")

    # Q4: 생산자가 실패하면 진행 중인 작업자가 취소되고 정리된다.
    try:
        await pipeline(source(), inspect, workers=2, max_pending=1)
    except* ValueError as errors:
        assert [str(error) for error in errors.exceptions] == ["입력 생산 실패"]
        assert cleaned.is_set()
    else:
        raise AssertionError("생산자 오류가 전달되지 않았습니다")


async def main():
    before = asyncio.all_tasks()
    await consumer_error()
    await producer_error()

    # Q2, Q5: 새 큐에서 빈 입력을 닫고, 완료 순서가 달라도 입력 순서로 보고한다.
    second_finished = asyncio.Event()
    completion = []

    async def inspect(item):
        if item == "first":
            await second_finished.wait()
        completion.append(item)
        if item == "second":
            second_finished.set()
        return item

    assert await pipeline(paths_from([]), inspect, max_pending=1) == []
    assert await pipeline(paths_from(["first", "second"]), inspect, max_pending=1) == ["first", "second"]
    assert completion == ["second", "first"]
    assert asyncio.all_tasks() == before


if __name__ == "__main__":
    asyncio.run(main())
    print("퀴즈 확인 완료")
