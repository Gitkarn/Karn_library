#!/usr/bin/env python3
"""pre-commit 훅 no-binary-data: 이진 데이터와 위치·크기 정책을 어긴 데이터 파일을 막는다.

규칙 (CONTRIBUTING.md "데이터 정책"):
  1. 심볼릭 링크와 역슬래시가 든 경로는 어디서든 거부한다.
  2. 이름의 어느 확장자 조각이든 아카이브·직렬화·DB·노트북 형식이면 실패한다 (대소문자 무시, x.ipynb.txt·x.csv.gz 포함).
  3. 내용에 NUL 바이트가 있거나 UTF-8로 읽히지 않으면 실패한다. 그림·글꼴(png jpg jpeg gif ico webp woff woff2 ttf otf)은
     docs/ 아래의 정적 자산이고 앞머리(magic)가 확장자와 맞을 때만 허용하며, 그 밖의 위치의 미디어는 실패한다.
  4. 새 강의 데이터는 .csv만, 실제 강의 폴더 examples/<트랙>/<슬러그>/ 아래(docs/programming/<트랙>/<슬러그>.md가 있는 곳)에서
     100KB(102400바이트) 이하일 때만 허용한다. .tsv .json .jsonl .txt는 ROLE_ALLOW의 역할별 파일(의존성 목록, C/C++ 기대 출력)만 허용한다.
     출처 README는 .md이므로 이 규칙의 대상이 아니다.
실패하면 정책 한 줄과 이스케이프한 파일명·사유만 출력한다. 파일 내용은 출력하지 않는다. 종료 코드: 0 통과, 1 위반.
저장소 루트에서 실행한다고 가정한다 (pre-commit이 그렇게 실행한다).
"""
import os
import re
import sys

BINARY_EXTS = {
    "zip", "tar", "gz", "tgz", "bz2", "xz", "7z", "rar", "zst", "lz4", "jar",
    "parquet", "feather", "arrow", "orc", "avro", "pkl", "pickle", "joblib",
    "npy", "npz", "h5", "hdf5", "hdf", "mat", "tfrecord", "pb",
    "pt", "pth", "ckpt", "onnx", "safetensors",
    "xlsx", "xlsm", "xls", "ods", "sav", "dta", "rds", "rdata",
    "sqlite", "sqlite3", "db", "mdb", "ipynb",
}
# 허용되는 그림·글꼴과 앞머리(magic). docs/ 아래에서만 허용한다. 현재 저장소에는 추적 중인 미디어가 없다.
MEDIA_MAGIC = {
    "png": (b"\x89PNG\r\n\x1a\n",), "jpg": (b"\xff\xd8\xff",), "jpeg": (b"\xff\xd8\xff",), "gif": (b"GIF87a", b"GIF89a"),
    "ico": (b"\0\0\1\0",), "webp": (b"RIFF",), "woff": (b"wOFF",), "woff2": (b"wOF2",),
    "ttf": (b"\0\1\0\0", b"true"), "otf": (b"OTTO",),
}
MEDIA_DIR = "docs/"
DATA_EXTS = {"csv", "tsv", "json", "jsonl", "txt"}
MAX_DATA_BYTES = 100 * 1024
# 강의 데이터가 아닌, 저장소가 이미 쓰는 역할별 텍스트 파일 (이름·위치 기준).
ROLE_ALLOW = (
    re.compile(r"requirements[A-Za-z0-9_.-]*\.txt"),  # 루트의 의존성 목록
    re.compile(r"examples/(?:c|cpp)/expected/[0-9]+\.txt"),  # C/C++ 예제의 기대 출력
)


def lesson_folder(path):
    """examples/<트랙>/<슬러그>/… 이고 docs/programming/<트랙>/<슬러그>.md가 있으면 True."""
    parts = path.split("/")
    return (len(parts) >= 4 and parts[0] == "examples" and "" not in parts and ".." not in parts
            and os.path.isfile(f"docs/programming/{parts[1]}/{parts[2]}.md"))


def violations(path):
    if "\\" in path:  # Linux에서는 일반 파일명 문자라 구분자로 해석하면 위치 판정과 실제 경로가 달라진다
        return "경로에 역슬래시"
    norm = path
    if os.path.islink(path):
        return "심볼릭 링크"
    pieces = os.path.basename(path).lower().split(".")[1:]  # 첫 조각은 이름이다
    if BINARY_EXTS & set(pieces):
        return "금지된 이진 형식"
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return "읽을 수 없음"
    last = pieces[-1] if pieces else ""
    if last in MEDIA_MAGIC:
        if not norm.startswith(MEDIA_DIR):
            return "docs/ 밖의 그림·글꼴"
        ok = data.startswith(MEDIA_MAGIC[last]) and (last != "webp" or data[8:12] == b"WEBP")  # RIFF....WEBP
        return None if ok else "그림·글꼴 형식 불일치"
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return "이진 내용"
    if b"\0" in data:
        return "이진 내용"
    if last in DATA_EXTS and not any(r.fullmatch(norm) for r in ROLE_ALLOW):
        if last != "csv":
            return "강의 데이터는 .csv만 허용"
        if not lesson_folder(path):
            return "강의 폴더 밖의 CSV"
        if len(data) > MAX_DATA_BYTES:
            return "CSV 100KB 초과"
    return None


def main(paths):
    bad = [(p, v) for p in paths if (v := violations(p))]
    if not bad:
        return 0
    print("정책: 이진 데이터·.ipynb·심볼릭 링크 금지, 강의 데이터는 강의 폴더(examples/<트랙>/<슬러그>/) 안의 100KB 이하 .csv만 (CONTRIBUTING.md 데이터 정책)")
    for p, v in bad:
        print(f"  {p!r}: {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
