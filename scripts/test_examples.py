"""Compile and execute every curriculum example; fail on missing files."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sanitize", action="store_true")
    args = parser.parse_args()
    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        for lang, ext, compiler, standard, total in [
            ("c", "c", "cc", "c17", 20),
            ("cpp", "cpp", "c++", "c++20", 30),
        ]:
            folder = ROOT / "examples" / lang
            expected = {folder / f"{i:02}.{ext}" for i in range(1, total + 1)}
            actual = set(folder.glob(f"*.{ext}"))
            if actual != expected:
                raise RuntimeError(f"Missing: {expected-actual}; unexpected: {actual-expected}")
            for source in sorted(actual):
                exe = Path(tmp) / "example"
                flags = ["-Wall", "-Wextra", "-Werror", "-O2"]
                if args.sanitize:
                    flags += ["-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-no-pie"]
                if lang == "cpp":
                    flags += ["-pthread"]
                subprocess.run([compiler, f"-std={standard}", *flags, str(source), "-o", str(exe)], check=True, timeout=60)
                result = subprocess.run([str(exe)], check=True, timeout=10, capture_output=True, text=True, env={**os.environ, "ASAN_OPTIONS":"detect_leaks=1:halt_on_error=1", "UBSAN_OPTIONS":"halt_on_error=1"})
                print(f"PASS {lang}/{source.name}: {result.stdout.strip()}", flush=True)
                count += 1
    print(f"PASS {count}/50 examples", flush=True)

if __name__ == "__main__":
    main()
