from pathlib import Path
from runpy import run_path
import tracemalloc
import unittest


demo = run_path(str(Path(__file__).with_name("demo.py")))
measure = demo["measure_memory"]


class MemoryChecks(unittest.TestCase):
    def test_tracing_starts_after_input_setup(self):
        earlier = bytearray(100)

        def allocate():
            self.assertIsNone(tracemalloc.get_object_traceback(earlier))
            return bytearray(len(earlier))

        result, _, _, changes = measure(allocate, compare=True)
        self.assertEqual(result, earlier)
        # 결과가 살아 있을 때 캡처한 스냅샷에는 이 코드의 할당이 남는다.
        self.assertTrue(any(
            item.count_diff > 0 and item.traceback[0].filename == __file__
            for item in changes
        ))

    def test_peak_and_current(self):
        def temporary():
            buffer = bytearray(100)
            return len(buffer)

        result, current, peak, _ = measure(temporary)
        self.assertEqual(result, 100)
        self.assertGreaterEqual(peak, max(0, current))

    def test_cache_depends_on_input(self):
        repeated, _, warm = demo["compare_strategies"](64, 8)
        unique, _, cold = demo["compare_strategies"](64, 64)
        self.assertEqual(repeated, 448)
        self.assertEqual(unique, 502)
        self.assertEqual((warm.hits, cold.hits), (56, 0))
        self.assertEqual(cold.currsize, cold.maxsize)

    def test_stream_is_consumed_once(self):
        source = iter([" a ", "ß", ""])
        self.assertEqual(demo["count_characters"](source), 3)
        self.assertEqual(list(source), [])

    def test_failure_and_recovery(self):
        def fail():
            raise ValueError("측정 중 실패")

        with self.assertRaisesRegex(ValueError, "측정 중 실패"):
            measure(fail)
        self.assertFalse(tracemalloc.is_tracing())
        self.assertEqual(measure(lambda: "복구")[0], "복구")

        tracemalloc.start()
        try:
            with self.assertRaisesRegex(RuntimeError, "독립된 추적 세션"):
                measure(lambda: None)
            self.assertTrue(tracemalloc.is_tracing())
        finally:
            tracemalloc.stop()


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(MemoryChecks)
    result = unittest.TestResult()
    suite.run(result)
    assert result.wasSuccessful(), result.failures + result.errors
    print("메모리 측정 퀴즈 5개 통과")
