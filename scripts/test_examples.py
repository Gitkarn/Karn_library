"""Compile and execute every curriculum example and check its output.

Tracks (see TRACKS): c and cpp are compiled from examples/<lang>/NN.<ext>, the
count is derived from the files. Deterministic examples are compared with
examples/<lang>/expected/NN.txt. Examples whose output varies between runs
(timing) are checked against invariants instead.

python runs every examples/python/<lesson>/*.py with `python -I` and compares
stdout with the sibling <name>.expected. stderr must be empty and the exit
status 0. A *_starter.py (lesson skeleton) is only run, it has no .expected.
stdin is the sibling <name>.stdin (UTF-8) if it exists, otherwise empty, so
input() never waits for a terminal.
To add a track (for example rust), write collect_<track> and run_<track>
functions and add one entry to TRACKS.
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


def collect_python():
    folder = ROOT / "examples" / "python"
    stray = sorted(p.name for p in folder.glob("*.py"))
    if stray:
        raise RuntimeError(f"python examples must be in examples/python/<lesson>/, found: {stray}")
    sources = sorted(folder.glob("*/*.py"))
    if not sources:
        raise RuntimeError(f"No examples found in {folder}")
    for source in sources:
        expected = source.with_suffix(".expected")
        if source.stem.endswith("_starter"):
            if expected.exists():
                raise RuntimeError(f"{source.relative_to(ROOT)} is a starter; remove {expected.name}")
        elif not expected.exists():
            raise RuntimeError(f"{source.relative_to(ROOT)} has no expected output; add {expected.name}")
    # Anything outside examples/python/<lesson>/ (deeper, or an .expected without its .py) would never run.
    orphans = sorted(p for p in folder.rglob("*.expected") if p not in {s.with_suffix(".expected") for s in sources})
    orphans += sorted(p for p in folder.rglob("*.stdin") if p not in {s.with_suffix(".stdin") for s in sources})
    orphans += sorted(p for p in folder.rglob("*.py") if p not in set(sources))
    if orphans:
        raise RuntimeError(f"python files not run (must be examples/python/<lesson>/<name>.py with <name>.expected; <name>.stdin needs <name>.py): {[p.relative_to(ROOT).as_posix() for p in orphans]}")
    return sources


def run_compiled(lang, ext, compiler, standard, source, tmp, sanitize):
    exe = Path(tmp) / "example"
    flags = ["-Wall", "-Wextra", "-Werror", "-O2"]
    if sanitize:
        flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]
    if lang == "cpp":
        flags += ["-pthread"]
    subprocess.run([compiler, f"-std={standard}", *flags, str(source), "-o", str(exe)], check=True, timeout=60)
    result = subprocess.run([str(exe)], check=True, timeout=10, capture_output=True, text=True, env={**os.environ, "ASAN_OPTIONS":"detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS":"halt_on_error=1"})
    check_output(lang, source, result.stdout)
    return f"{lang}/{source.name}", result.stdout.strip()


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


# track name -> (collect() -> sources, run(source, tmp, sanitize) -> (name, stdout to show)).
TRACKS = {
    lang: (lambda lang=lang, ext=ext: collect(lang, ext),
           lambda source, tmp, sanitize, lang=lang, ext=ext, cc=compiler, std=standard: run_compiled(lang, ext, cc, std, source, tmp, sanitize))
    for lang, ext, compiler, standard in LANGS
}
TRACKS["python"] = (collect_python, run_python)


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
