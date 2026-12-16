#!/usr/bin/env python3
"""pre-commit 훅 no-binary-data: 이진 데이터와 위치·크기 정책을 어긴 데이터 파일을 막는다.

규칙 (CONTRIBUTING.md "데이터 정책"):
  1. 확장자가 범용 아카이브·직렬화·DB·노트북 형식이면 실패 (대소문자 무시, 마지막 확장자 기준이라 .csv.gz도 막힌다).
  2. 내용에 NUL 바이트가 있거나 UTF-8로 읽히지 않으면 실패 (그림·글꼴 확장자는 제외).
  3. 데이터 파일(.csv .tsv .json .jsonl .txt, 이름 어디에든 이 확장자 조각이 있는 경우 포함)은
     examples/<트랙>/<강의 폴더>/ 아래(또는 루트의 requirements*.txt)이고 100KB(102400바이트) 이하일 때만 허용한다.
실패하면 정책 한 줄과 파일명만 출력한다. 파일 내용은 출력하지 않는다. 종료 코드: 0 통과, 1 위반.
"""
import fnmatch
import os
import sys

BINARY_EXTS = {
    "zip", "tar", "gz", "tgz", "bz2", "xz", "7z", "rar", "zst", "lz4", "jar",
    "parquet", "feather", "arrow", "orc", "avro", "pkl", "pickle", "joblib",
    "npy", "npz", "h5", "hdf5", "hdf", "mat", "tfrecord", "pb",
    "pt", "pth", "ckpt", "onnx", "safetensors",
    "xlsx", "xlsm", "xls", "ods", "sav", "dta", "rds", "rdata",
    "sqlite", "sqlite3", "db", "mdb", "ipynb",
}
# 내용 검사를 면제하는 형식 (현재 저장소가 허용하는 그림·글꼴). svg는 텍스트라 면제가 필요 없다.
MEDIA_EXTS = {"png", "jpg", "jpeg", "gif", "ico", "webp", "woff", "woff2", "ttf", "otf", "eot"}
DATA_EXTS = {"csv", "tsv", "json", "jsonl", "txt"}
MAX_DATA_BYTES = 100 * 1024


def in_lesson_folder(path):
    parts = path.replace("\\", "/").split("/")
    return len(parts) >= 4 and parts[0] == "examples" and "" not in parts and ".." not in parts


def violations(path):
    name = os.path.basename(path).lower()
    pieces = name.split(".")[1:]  # 첫 조각은 이름이므로 확장자 후보에서 뺀다 (".csv"만 있는 이름도 포함)
    last = pieces[-1] if pieces else ""
    if last in BINARY_EXTS:
        return "금지된 이진 형식"
    if os.path.islink(path) or not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return "읽을 수 없음"
    if last not in MEDIA_EXTS:
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            return "이진 내용"
        if b"\0" in data:
            return "이진 내용"
    if DATA_EXTS & set(pieces):
        root_requirements = "/" not in path.replace("\\", "/") and fnmatch.fnmatch(name, "requirements*.txt")
        if not (in_lesson_folder(path) or root_requirements):
            return "강의 폴더 밖의 데이터 파일"
        if len(data) > MAX_DATA_BYTES:
            return "데이터 파일 100KB 초과"
    return None


def main(paths):
    bad = [(p, v) for p in paths if (v := violations(p))]
    if not bad:
        return 0
    print("정책: 이진 데이터·.ipynb 금지, 데이터 파일은 강의 폴더(examples/<트랙>/<강의>/) 안의 100KB 이하 텍스트만 (CONTRIBUTING.md 데이터 정책)")
    for p, v in bad:
        print(f"  {p}: {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
