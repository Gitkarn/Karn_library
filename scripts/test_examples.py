"""Compile and execute every curriculum example and check its output.

The example count is derived from examples/<lang>/NN.<ext>. Deterministic
examples are compared with examples/<lang>/expected/NN.txt. Examples whose
output varies between runs (timing) are checked against invariants instead.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

LANGS = [
    ("c", "c", "cc", "c17"),
    ("cpp", "cpp", "c++", "c++20"),
]


def _seconds(out):
    # c/20: "%f\n" of elapsed CPU seconds from clock().
    if not re.fullmatch(r"\d+\.\d{6}\n", out) or not 0 <= float(out) < 10:
        raise AssertionError(f"expected 'S.ffffff' seconds below 10, got {out!r}")


def _sum_and_nanoseconds(out):
    # cpp/30: "<sum> <elapsed ns>" without trailing newline.
    m = re.fullmatch(r"(\d+) (\d+)", out)
    if not m or m.group(1) != "10000" or int(m.group(2)) >= 10**10:
        raise AssertionError(f"expected '10000 <ns below 1e10>', got {out!r}")


# Non-deterministic examples: checked by invariant, not by expected/NN.txt.
INVARIANTS = {
    "c/20.c": _seconds,
    "cpp/30.cpp": _sum_and_nanoseconds,
}
# Examples checked by exit status only (neither expected output nor invariant).
EXIT_STATUS_ONLY = set()


def collect(lang, ext):
    folder = ROOT / "examples" / lang
    sources = sorted(folder.glob(f"*.{ext}"))
    if not sources:
        raise RuntimeError(f"No examples found in {folder}")
    expected = {folder / f"{i:02}.{ext}" for i in range(1, len(sources) + 1)}
    if set(sources) != expected:
        raise RuntimeError(f"Examples must be numbered 01..{len(sources):02}; missing: {sorted(expected - set(sources))}; unexpected: {sorted(set(sources) - expected)}")
    stale = {p.stem for p in (folder / "expected").glob("*.txt")} - {s.stem for s in sources}
    if stale:
        raise RuntimeError(f"expected output without example in {lang}: {sorted(stale)}")
    return sources


def check_output(lang, source, stdout):
    key = f"{lang}/{source.name}"
    expected = source.parent / "expected" / f"{source.stem}.txt"
    if key in INVARIANTS:
        if expected.exists():
            raise RuntimeError(f"{key} uses an invariant check; remove {expected}")
        INVARIANTS[key](stdout)
    elif expected.exists():
        if stdout != expected.read_text():
            raise AssertionError(f"{key} output {stdout!r} != expected {expected.read_text()!r}")
    elif key not in EXIT_STATUS_ONLY:
        raise RuntimeError(f"{key} has no expected output; add {expected} or an invariant check")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sanitize", action="store_true")
    args = parser.parse_args()
    groups = [(lang, ext, compiler, standard, collect(lang, ext)) for lang, ext, compiler, standard in LANGS]
    total = sum(len(g[4]) for g in groups)
    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        for lang, ext, compiler, standard, sources in groups:
            for source in sources:
                exe = Path(tmp) / "example"
                flags = ["-Wall", "-Wextra", "-Werror", "-O2"]
                if args.sanitize:
                    flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]
                if lang == "cpp":
                    flags += ["-pthread"]
                subprocess.run([compiler, f"-std={standard}", *flags, str(source), "-o", str(exe)], check=True, timeout=60)
                result = subprocess.run([str(exe)], check=True, timeout=10, capture_output=True, text=True, env={**os.environ, "ASAN_OPTIONS":"detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS":"halt_on_error=1"})
                check_output(lang, source, result.stdout)
                print(f"PASS {lang}/{source.name}: {result.stdout.strip()}", flush=True)
                count += 1
    print(f"PASS {count}/{total} examples", flush=True)

if __name__ == "__main__":
    main()
