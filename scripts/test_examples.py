"""Compile and execute every curriculum example and check its output.

Tracks (see TRACKS): c and cpp are compiled from examples/<lang>/NN.<ext>, the
count is derived from the files. Deterministic examples are compared with
examples/<lang>/expected/NN.txt. Examples whose output varies between runs
(timing) are checked against invariants instead.
The C track also builds lesson 17 from separate objects and runs the locality benchmark.

The Python tracks run every examples/<track>/<lesson>/*.py with `python -I` and compare
stdout with the sibling <name>.expected. stderr must be empty and the exit
status 0. A *_starter.py (lesson skeleton) is only run, it has no .expected.
stdin is the sibling <name>.stdin (UTF-8) if it exists, otherwise empty, so
input() never waits for a terminal.
data-science is run like python (examples/data-science/<lesson>/*.py) but needs the numpy, pandas and scikit-learn versions pinned in
requirements-data.txt; a missing or different one is a FAILURE, not a skip (other tracks never import them).
rust, rust-intermediate and rust-advanced run every examples/<track>/<lesson>/*.rs: rustc --edition 2024 -D warnings, then the same checks as python
(exit 0, empty stderr, stdout == <name>.expected, stdin from <name>.stdin, 10 second limit, 60 second build limit).
Two more kinds of file replace <name>.expected: <name>.compile_fail lists, one per line, substrings that rustc's
stderr must contain (an error code such as E0382, a core phrase); rustc must fail and no other error code or
error without a code (also a warning turned into an error by -D warnings) may appear unless a line of the file names it.
<name>.panic does the same for stderr of a run that must panic (exit status 101), <name>.main_err for a run that
ends with exit status 1 (a main that returns Err; checked on Linux); none of these files may be empty.
<name>.test is a companion of <name>.expected (never of another marker): after the normal run the example is built again
with `rustc --test` (what `cargo test` does) and run. Every line of the file must be a substring of stdout, stderr must
be empty, and exactly one line must start with `test result: ok.` (exit status 0) or `test result: FAILED.` (exit status
101). Test lines come out in varying order and the summary carries a time, so list single lines, never the whole output.
A missing or too old rustc (edition 2024 needs 1.85) is a FAILURE, never a silent skip, so CI cannot go green
without running these examples; to work without Rust use --track python (or c, cpp).
Rust advanced also checks a C17 object linked into Rust (the C object is instrumented under --sanitize),
release timing invariants, and the parallel analyzer's CLI against the sequential mode and input errors.
The Rust intermediate Cargo projects are checked separately with cargo test.
To add a track, write collect_<track> and run_<track> functions and add one entry to TRACKS.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

# (lang, extension, compiler, standard) of the tracks compiled from examples/<lang>/NN.<ext>.
LANGS = [
    ("c", "c", "cc", "c17"),
    ("cpp", "cpp", "c++", "c++20"),
]


def _seconds(out):
    # c/20: "%f\n" of elapsed CPU seconds from clock().
    if not re.fullmatch(r"\d+\.\d{6}\n", out) or not 0 <= float(out) < 10:
        raise AssertionError(f"expected 'S.ffffff' seconds below 10, got {out!r}")


def _sum_and_nanoseconds(out):
    # cpp/30: "<sum> <median ns>" without trailing newline.
    if not re.fullmatch(r"10000 [0-9]+", out):
        raise AssertionError(f"expected '10000 <nonnegative ns>', got {out!r}")


def _locality_sum(out):
    # Locality checks each warmup and measured sum internally before printing its summary.
    if out.splitlines()[:1] != ["sum=524288 samples=7"]:
        raise AssertionError(f"expected locality sum and sample count, got {out!r}")


# Non-deterministic examples: checked by invariant, not by expected/NN.txt.
INVARIANTS = {
    "c/20.c": _seconds,
    "c/benchmark/locality.c": _locality_sum,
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
    if lang == "c":
        sources.append(folder / "benchmark" / "locality.c")
    return sources


def check_output(source, stdout):
    key = source.relative_to(ROOT / "examples").as_posix()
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


# Files that state what a <name>.<ext> example must do (exactly one per example; none for a *_starter).
RUST_MARKERS = (".expected", ".compile_fail", ".panic", ".main_err")
MARKERS = {"python": (".expected",), "python-intermediate": (".expected",), "python-advanced": (".expected",),
           "data-structures": (".expected",), "algorithms": (".expected",), "data-science": (".expected",),
           "rust": RUST_MARKERS,
           "rust-intermediate": RUST_MARKERS, "rust-advanced": RUST_MARKERS,
           "c-basics": (".expected",), "cpp-basics": (".expected",)}
COMPANIONS = {track: (".test",) for track in ("rust", "rust-intermediate", "rust-advanced")}
ALL_MARKERS = (".expected", ".compile_fail", ".panic", ".main_err", ".test", ".stdin")


def collect_lessons(track, ext, *, excluded_projects=()):
    folder = ROOT / "examples" / track
    stray = sorted(p.name for p in folder.glob(f"*.{ext}"))
    if stray:
        raise RuntimeError(f"{track} examples must be in examples/{track}/<lesson>/, found: {stray}")
    def lesson_paths(paths):
        return [p for p in paths if p.relative_to(folder).parts[0] not in excluded_projects]

    sources = sorted(lesson_paths(folder.glob(f"*/*.{ext}")))
    if not sources:
        raise RuntimeError(f"No examples found in {folder}")
    for source in sources:
        rel = source.relative_to(ROOT)
        found = [m for m in MARKERS[track] if source.with_suffix(m).exists()]
        extra = [m for m in COMPANIONS.get(track, ()) if source.with_suffix(m).exists()]
        if source.stem.endswith("_starter"):
            if found or extra:
                raise RuntimeError(f"{rel} is a starter; remove {[source.with_suffix(m).name for m in found + extra]}")
        elif len(found) != 1:
            names = " or ".join(source.with_suffix(m).name for m in MARKERS[track])
            raise RuntimeError(f"{rel} needs exactly one of {names}, found {len(found)}")
        elif extra and found != [".expected"]:
            raise RuntimeError(f"{rel} may have {extra} only next to {source.with_suffix('.expected').name}, found {found}")
    # Anything outside examples/<track>/<lesson>/ (deeper, or a marker file without its source) would never run.
    source_set = set(sources)
    orphans = sorted(p for m in ALL_MARKERS for p in lesson_paths(folder.rglob(f"*{m}")) if p.with_suffix(f".{ext}") not in source_set)
    modules = {folder / lesson / "support" / module for lesson, module in (
        ("c-ffi", "ffi.rs"), ("optimization", "sum.rs"), ("parallel-file-analyzer", "analyzer.rs"),
    )} if track == "rust-advanced" else set()
    orphans += sorted(p for p in lesson_paths(folder.rglob(f"*.{ext}")) if p not in source_set | modules)
    orphans += sorted(p for m in ALL_MARKERS for p in lesson_paths(folder.rglob(f"*{m}")) if m not in MARKERS[track] + COMPANIONS.get(track, ()) + (".stdin",))
    if orphans:
        raise RuntimeError(f"{track} files not run (must be examples/{track}/<lesson>/<name>.{ext} with one of {MARKERS[track]}; <name>.stdin and {COMPANIONS.get(track, ())} need <name>.{ext}): {sorted({p.relative_to(ROOT).as_posix() for p in orphans})}")
    return sources


def collect_rust(track, *, excluded_projects=()):
    try:
        out = subprocess.run(["rustc", "--version"], check=True, capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError) as e:
        raise RuntimeError(f"rustc not found or not working ({type(e).__name__}); install Rust >= 1.85 with rustup, or run --track python") from None
    m = re.match(r"rustc (\d+)\.(\d+)", out)
    if not m or (int(m.group(1)), int(m.group(2))) < (1, 85):
        raise RuntimeError(f"edition 2024 needs rustc >= 1.85, found {out.strip()!r}")
    return collect_lessons(track, "rs", excluded_projects=excluded_projects)


def collect_data_science():
    # numpy·pandas·scikit-learn 예제는 requirements-data.txt의 고정 버전에서만 출력이 보장된다. 없거나 다르면 조용히 넘어가지 않고 실패한다.
    # (핀 이름, import 이름) 순서다. scipy 같은 전이 의존성은 핀 파일에서만 고정하고 러너는 직접 쓰는 세 라이브러리만 확인한다.
    pins = (ROOT / "requirements-data.txt").read_text(encoding="utf-8")
    for lib, mod in (("numpy", "numpy"), ("pandas", "pandas"), ("scikit-learn", "sklearn")):
        want = re.search(rf"^{lib}==(\S+)", pins, re.M).group(1)
        probe = subprocess.run([sys.executable, "-I", "-c", f"import {mod}; print({mod}.__version__)"], capture_output=True, text=True, timeout=60)
        got = probe.stdout.strip() if probe.returncode == 0 else None
        if got != want:
            raise RuntimeError(f"data-science examples need {lib}=={want}, found {got or 'none'}; run pip install -r requirements-data.txt, or use --track python")
    return collect_lessons("data-science", "py")


def run_compiled(lang, ext, compiler, standard, source, tmp, sanitize):
    exe = Path(tmp) / "example"
    flags = ["-Wall", "-Wextra", "-Werror", "-O2"]
    if sanitize:
        flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]
    if lang == "cpp":
        flags += ["-pthread"]
    name = source.relative_to(ROOT / "examples").as_posix()
    build = [compiler, f"-std={standard}", *flags]
    env = {**os.environ, "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS": "halt_on_error=1"}
    if name == "c/benchmark/locality.c":
        build.append("-pedantic")
    subprocess.run([*build, str(source), "-o", str(exe)], check=True, timeout=60)
    result = subprocess.run([str(exe)], check=True, timeout=10, capture_output=True, text=True, env=env)
    check_output(source, result.stdout)

    if name == "c/17.c":
        main_obj = Path(tmp) / "main.o"
        adjust_obj = Path(tmp) / "adjust.o"
        adjust_source = source.parent / "linking" / "adjust.c"
        subprocess.run([*build, "-pedantic", "-DLESSON17_SPLIT", "-c", str(source), "-o", main_obj], check=True, timeout=60)
        subprocess.run([*build, "-pedantic", "-c", adjust_source, "-o", adjust_obj], check=True, timeout=60)
        subprocess.run([*build, main_obj, adjust_obj, "-o", exe], check=True, timeout=60)
        split_result = subprocess.run([exe], check=True, timeout=10, capture_output=True, text=True, env=env)
        if split_result.stderr:
            raise AssertionError(f"{name} split executable wrote to stderr: {split_result.stderr!r}")
        check_output(source, split_result.stdout)
        return f"{name} (single and split)", result.stdout.strip()
    if name == "c/benchmark/locality.c":
        if result.stderr:
            raise AssertionError(f"{name} wrote to stderr: {result.stderr!r}")
        return name, result.stdout.splitlines()[0]
    if name == "cpp/30.cpp":
        direct = subprocess.run([str(exe), "sum"], check=True, timeout=10, capture_output=True, text=True, env=env)
        if direct.stderr:
            raise AssertionError(f"{name} sum mode wrote to stderr: {direct.stderr!r}")
        check_output(source, direct.stdout)
    return name, result.stdout.strip()


def _clip(text, limit=500):
    return text if len(text) <= limit else text[:limit] + f"... ({len(text) - limit} more characters)"


def run_python(source, tmp, sanitize):
    # Same interpreter as `python3 -I` in CI. -X utf8 because -I ignores PYTHONIOENCODING and the locale.
    name = source.relative_to(ROOT / "examples").as_posix()
    stdin_file = source.with_suffix(".stdin")
    stdin_text = stdin_file.read_text(encoding="utf-8") if stdin_file.exists() else ""
    try:
        result = subprocess.run([sys.executable, "-I", "-X", "utf8", str(source)], input=stdin_text, timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT)
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} timed out after 10 seconds") from None
    if result.returncode:
        raise AssertionError(f"{name} exited {result.returncode}: {_clip(result.stderr.strip())}")
    if result.stderr:
        raise AssertionError(f"{name} wrote to stderr: {_clip(result.stderr)!r}")
    if not source.stem.endswith("_starter"):
        expected = source.with_suffix(".expected").read_text(encoding="utf-8")
        if result.stdout != expected:
            raise AssertionError(f"{name} output {_clip(result.stdout)!r} != expected {_clip(expected)!r}")
    return name, ""


def rust_build_flags(source, tmp, sanitize):
    lesson = source.parent.relative_to(ROOT / "examples").as_posix()
    if lesson == "rust-advanced/optimization":
        return ["-C", "opt-level=3"]
    if lesson != "rust-advanced/c-ffi":
        return []

    obj = Path(tmp) / "byte_stats.o"
    compile_flags = ["-std=c17", "-Wall", "-Wextra", "-Werror", "-pedantic"]
    link_flags = ["-C", f"link-arg={obj}"]
    if sanitize:
        instrumentation = "-fsanitize=address,undefined"
        compile_flags += [instrumentation, "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-g"]
        # rustc links with -nodefaultlibs, so name GCC's runtimes explicitly.
        link_flags += ["-l", "dylib=asan", "-l", "dylib=ubsan", "-C", "link-arg=-no-pie"]
    subprocess.run(["cc", *compile_flags, "-c", source.parent / "support/byte_stats.c", "-o", obj],
                   check=True, timeout=60)
    return link_flags


ANALYZER = "rust-advanced/parallel-file-analyzer/demo.rs"


def analyzer_args():
    folder = "examples/rust-advanced/parallel-file-analyzer/fixtures"
    return [f"{folder}/{name}.csv" for name in ("beta", "empty", "alpha")]


def check_analyzer_cli(exe, tmp, expected):
    def run(*args):
        return subprocess.run([exe, *args], timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT)

    paths = analyzer_args()
    for mode in (["--sequential"], ["--workers", "1"], ["--workers", "100"]):
        result = run(*mode, *paths)
        if result.returncode or result.stderr or result.stdout != expected:
            raise AssertionError(f"analyzer mode {mode} did not match parallel output: {result}")

    invalid = Path(tmp) / "invalid.txt"
    invalid.write_bytes(b"\xff")
    missing = Path(tmp) / "missing.txt"
    failures = [
        ([], "usage:"),
        (["--workers", "0", *paths], "--workers needs a positive integer"),
        (["--workers", "2", paths[0], missing, invalid], "missing.txt"),
        ([paths[0], invalid], "invalid.txt"),
    ]
    for args, message in failures:
        result = run(*args)
        if result.returncode != 1 or result.stdout or message not in result.stderr:
            raise AssertionError(f"analyzer did not reject input with {message!r}: {result}")


def check_rust_timings(exe, expected, labels):
    result = subprocess.run([exe, "--timings"], timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT)
    pattern = re.escape(expected) + "".join(rf"{label}=[0-9]+\n" for label in labels)
    if result.returncode or result.stderr or not re.fullmatch(pattern, result.stdout):
        raise AssertionError(f"unexpected release timing output: {result}")


def run_rust(source, tmp, sanitize):
    name = source.relative_to(ROOT / "examples").as_posix()
    exe = Path(tmp) / "example"
    exe.unlink(missing_ok=True)
    flags = rust_build_flags(source, tmp, sanitize)
    env = os.environ.copy()
    if sanitize and name.startswith("rust-advanced/c-ffi/"):
        env.update(ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
    build = ["rustc", "--edition", "2024", "-D", "warnings", "--crate-name", "example", *flags, "-o", exe, source]
    try:
        built = subprocess.run(build, timeout=60, capture_output=True, encoding="utf-8", cwd=ROOT)
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} did not build within 60 seconds") from None

    def required(suffix):
        return [ln for ln in source.with_suffix(suffix).read_text(encoding="utf-8").splitlines() if ln.strip()]

    if source.with_suffix(".compile_fail").exists():
        want = required(".compile_fail")
        codes = set(re.findall(r"error\[(E\d{4})\]", built.stderr))
        # An error without a code must be named by a line of the file (for example a deny-by-default lint).
        uncoded = [ln for ln in built.stderr.splitlines() if re.match(r"error(?!\[)", ln) and "aborting due to" not in ln and not any(w in ln for w in want)]
        # Fail for the stated reasons only: every error code printed is one the file names, no other error appears.
        if not want or built.returncode == 0 or uncoded or any(w not in built.stderr for w in want) or not codes <= set(re.findall(r"E\d{4}", "\n".join(want))):
            raise AssertionError(f"{name} must fail to compile with exactly {want}, got exit {built.returncode}: {_clip(built.stderr.strip())}")
        return name, ""
    if built.returncode:
        raise AssertionError(f"{name} did not compile: {_clip(built.stderr.strip())}")
    if built.stderr:
        raise AssertionError(f"{name} compiled with output on stderr: {_clip(built.stderr)!r}")
    stdin_file = source.with_suffix(".stdin")
    stdin_text = stdin_file.read_text(encoding="utf-8") if stdin_file.exists() else ""
    try:
        args = analyzer_args() if name == ANALYZER else []
        result = subprocess.run([exe, *args], input=stdin_text, timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT, env=env)
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} timed out after 10 seconds") from None
    for suffix, status in ((".panic", 101), (".main_err", 1)):
        if source.with_suffix(suffix).exists():
            want = required(suffix)
            if not want or result.returncode != status or any(w not in result.stderr for w in want):
                raise AssertionError(f"{name} must exit {status} with stderr containing {want}, got exit {result.returncode}: {_clip(result.stderr.strip())}")
            return name, ""
    if result.returncode:
        raise AssertionError(f"{name} exited {result.returncode}: {_clip(result.stderr.strip())}")
    if result.stderr:
        raise AssertionError(f"{name} wrote to stderr: {_clip(result.stderr)!r}")
    if not source.stem.endswith("_starter"):
        expected = source.with_suffix(".expected").read_text(encoding="utf-8")
        if result.stdout != expected:
            raise AssertionError(f"{name} output {_clip(result.stdout)!r} != expected {_clip(expected)!r}")
        if source.with_suffix(".test").exists():
            run_rust_tests(source, name, tmp, flags, env)
        if name == ANALYZER:
            check_analyzer_cli(exe, tmp, expected)
        if name == "rust-advanced/optimization/demo.rs":
            check_rust_timings(exe, expected, ("staged_median_ns", "fused_median_ns"))
        if name == "rust-advanced/optimization/practice_solution.rs":
            check_rust_timings(exe, expected, ("median_ns",))
    return name, ""


def run_rust_tests(source, name, tmp, flags, env):
    """Build the example as a test harness (`rustc --test`, like `cargo test`) and check the .test lines."""
    want = [ln for ln in source.with_suffix(".test").read_text(encoding="utf-8").splitlines() if ln.strip()]
    verdicts = [ln for ln in want if ln.startswith(("test result: ok.", "test result: FAILED."))]
    if len(verdicts) != 1:
        raise AssertionError(f"{name}: the .test file needs exactly one 'test result: ok.' or 'test result: FAILED.' line, found {verdicts}")
    exe = Path(tmp) / "example_test"
    exe.unlink(missing_ok=True)
    build = ["rustc", "--edition", "2024", "-D", "warnings", "--test", "--crate-name", "example", *flags, "-o", exe, source]
    try:
        built = subprocess.run(build, timeout=60, capture_output=True, encoding="utf-8", cwd=ROOT)
        result = subprocess.run([exe], timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT, env=env) if not built.returncode else None
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} test build or run timed out") from None
    if result is None or built.stderr:
        raise AssertionError(f"{name} did not build with --test: {_clip(built.stderr.strip())}")
    status = 0 if verdicts[0].startswith("test result: ok.") else 101
    if result.returncode != status or result.stderr or any(w not in result.stdout for w in want):
        raise AssertionError(f"{name} tests must exit {status} with empty stderr and stdout containing {want}, got exit {result.returncode}: {_clip(result.stdout.strip())} {_clip(result.stderr.strip())}")


def run_compiled_basics(compiler, std, source, tmp, sanitize):
    name = source.relative_to(ROOT / "examples").as_posix()
    exe = Path(tmp) / "example"
    exe.unlink(missing_ok=True)
    flags = ["-Wall", "-Wextra", "-Werror", "-O2"]
    if sanitize:
        flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]
    build = [compiler, f"-std={std}", *flags, str(source), "-o", str(exe)]
    try:
        built = subprocess.run(build, timeout=60, capture_output=True, encoding="utf-8", cwd=ROOT)
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} did not build within 60 seconds") from None
    if built.returncode:
        raise AssertionError(f"{name} did not compile: {_clip(built.stderr.strip())}")
    if built.stderr:
        raise AssertionError(f"{name} compiled with output on stderr: {_clip(built.stderr)!r}")
    stdin_file = source.with_suffix(".stdin")
    stdin_text = stdin_file.read_text(encoding="utf-8") if stdin_file.exists() else ""
    env = {**os.environ, "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS": "halt_on_error=1"}
    try:
        result = subprocess.run([str(exe)], input=stdin_text, timeout=10, capture_output=True, encoding="utf-8", cwd=ROOT, env=env)
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} timed out after 10 seconds") from None
    if result.returncode:
        raise AssertionError(f"{name} exited {result.returncode}: {_clip(result.stderr.strip())}")
    if result.stderr:
        raise AssertionError(f"{name} wrote to stderr: {_clip(result.stderr)!r}")
    if not source.stem.endswith("_starter"):
        expected = source.with_suffix(".expected").read_text(encoding="utf-8")
        if result.stdout != expected:
            raise AssertionError(f"{name} output {_clip(result.stdout)!r} != expected {_clip(expected)!r}")
    return name, ""


# track name -> (collect() -> sources, run(source, tmp, sanitize) -> (name, stdout to show)).
TRACKS = {
    lang: (lambda lang=lang, ext=ext: collect(lang, ext),
           lambda source, tmp, sanitize, lang=lang, ext=ext, cc=compiler, std=standard: run_compiled(lang, ext, cc, std, source, tmp, sanitize))
    for lang, ext, compiler, standard in LANGS
}
TRACKS["python"] = (lambda: collect_lessons("python", "py"), run_python)
TRACKS["python-intermediate"] = (lambda: collect_lessons("python-intermediate", "py"), run_python)
TRACKS["python-advanced"] = (lambda: collect_lessons("python-advanced", "py"), run_python)
TRACKS["data-structures"] = (lambda: collect_lessons("data-structures", "py"), run_python)
TRACKS["algorithms"] = (lambda: collect_lessons("algorithms", "py"), run_python)
TRACKS["data-science"] = (collect_data_science, run_python)
TRACKS["rust"] = (lambda: collect_rust("rust"), run_rust)
TRACKS["rust-intermediate"] = (
    lambda: collect_rust(
        "rust-intermediate", excluded_projects=("prepare", "testing-and-documentation", "word-frequency-cli")
    ),
    run_rust,
)
TRACKS["rust-advanced"] = (lambda: collect_rust("rust-advanced"), run_rust)
TRACKS["c-basics"] = (lambda: collect_lessons("c-basics", "c"), lambda source, tmp, sanitize: run_compiled_basics("cc", "c17", source, tmp, sanitize))
TRACKS["cpp-basics"] = (lambda: collect_lessons("cpp-basics", "cpp"), lambda source, tmp, sanitize: run_compiled_basics("c++", "c++20", source, tmp, sanitize))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sanitize", action="store_true")
    parser.add_argument("--track", choices=list(TRACKS), action="append", help="run only these tracks (default: all)")
    args = parser.parse_args()
    groups = [(track, TRACKS[track][0](), TRACKS[track][1]) for track in TRACKS if track in (args.track or TRACKS)]
    total = sum(len(g[1]) for g in groups)
    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        for track, sources, run in groups:
            for source in sources:
                name, shown = run(source, tmp, args.sanitize)
                print(f"PASS {name}: {shown}" if shown else f"PASS {name}", flush=True)
                count += 1
            print(f"PASS {track} {len(sources)}/{len(sources)}", flush=True)
    print(f"PASS {count}/{total} examples", flush=True)

if __name__ == "__main__":
    main()
