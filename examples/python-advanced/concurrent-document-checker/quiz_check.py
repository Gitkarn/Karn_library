from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch


checker = run_path(str(Path(__file__).with_name("demo.py")))
ordered_reports = checker["ordered_reports"]
pool_globals = ordered_reports.__globals__


class ConcurrencyChecks(unittest.TestCase):
    def test_slower_first_item_preserves_order(self):
        second_ready = Event()
        taken = []

        def paths():
            for name in ("first", "second", "third"):
                taken.append(name)
                yield name

        class SignallingPool(ThreadPoolExecutor):
            def submit(self, fn, name):
                future = super().submit(fn, name)
                if name == "second":
                    future.add_done_callback(lambda _: second_ready.set())
                return future

        def inspect(name):
            if name == "first":
                assert second_ready.wait(timeout=2)
            return name

        with patch.dict(pool_globals, ThreadPoolExecutor=SignallingPool):
            with closing(ordered_reports(paths(), inspect, jobs=2)) as reports:
                self.assertEqual(next(reports), "first")
                self.assertEqual(taken, ["first", "second"])
                self.assertTrue(second_ready.is_set())
                self.assertEqual(list(reports), ["second", "third"])

    def test_read_error_is_a_report_and_next_file_is_read(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            invalid = root / "invalid.md"
            invalid.write_bytes(b"\xff")
            valid = root / "valid.md"
            valid.write_text("ok\n", encoding="utf-8")
            names = [str(root / "missing.md"), str(invalid), str(valid)]

            def inspect(name):
                return checker["inspect_document"](name, max_width=80)

            paths = list(ordered_reports(names, inspect, jobs=2))
            self.assertEqual([r.error for r in paths], [
                "파일 읽기 실패", "UTF-8 디코딩 실패", None,
            ])
            self.assertEqual(paths[-1].findings, ())

    def test_worker_exception_propagates_and_joins(self):
        second_finished = Event()

        def inspect(name):
            if name == "broken":
                raise ValueError("검사 실패")
            second_finished.set()
            return name

        # 두 번째 작업은 취소되거나 완료되어야 한다.
        futures = []

        class RecordingPool(ThreadPoolExecutor):
            def submit(self, *args, **kwargs):
                future = super().submit(*args, **kwargs)
                futures.append(future)
                return future

        with patch.dict(pool_globals, ThreadPoolExecutor=RecordingPool):
            with self.assertRaisesRegex(ValueError, "검사 실패"):
                list(ordered_reports(["broken", "next"], inspect, jobs=2))
        self.assertEqual(len(futures), 2)
        self.assertTrue(futures[1].cancelled() or second_finished.is_set())
        self.assertTrue(all(future.done() for future in futures))
        self.assertEqual(list(ordered_reports(["retry"], inspect, jobs=2)), ["retry"])

    def test_consumer_interrupt_cancels_waiting_and_joins_running(self):
        entered, release, finished = Event(), Event(), Event()
        futures = []

        class SingleThreadPool(ThreadPoolExecutor):
            def __init__(self, *, max_workers):
                self_test.assertEqual(max_workers, 3)
                super().__init__(max_workers=1)

            def submit(self, *args, **kwargs):
                future = super().submit(*args, **kwargs)
                futures.append(future)
                return future

            def shutdown(self, *, wait, cancel_futures):
                # 먼저 대기 작업을 취소한 뒤 실행 중인 작업을 풀어 준다.
                self_test.assertTrue(wait and cancel_futures)
                super().shutdown(wait=False, cancel_futures=True)
                release.set()
                super().shutdown(wait=True)

        def inspect(name, *, max_width=80):
            if name == "running":
                entered.set()
                assert release.wait(timeout=2)
                finished.set()
            return name

        def interrupt_output(reports, *, total):
            self.assertEqual(total, 3)
            self.assertEqual(next(reports), "first")
            self.assertTrue(entered.wait(timeout=2))
            raise KeyboardInterrupt

        self_test = self
        with (
            patch.dict(pool_globals, ThreadPoolExecutor=SingleThreadPool, inspect_document=inspect),
            patch.dict(checker["base"], print_report=interrupt_output),
        ):
            self.assertEqual(checker["main"](["--jobs", "3", "first", "running", "queued"]), 130)
        self.assertTrue(futures[-1].cancelled())
        self.assertTrue(finished.is_set())
        self.assertEqual(list(ordered_reports(["restored"], inspect, jobs=2)), ["restored"])

    def test_invalid_limit_and_empty_input(self):
        with self.assertRaises(ValueError):
            list(ordered_reports(["item"], str, jobs=0))
        self.assertEqual(list(ordered_reports([], str, jobs=3)), [])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ConcurrencyChecks)
    result = unittest.TestResult()
    suite.run(result)
    assert result.wasSuccessful(), result.failures + result.errors
    print("동시 문서 검사 퀴즈 5개 통과")
