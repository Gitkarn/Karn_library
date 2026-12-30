import argparse


def count_words(line: str) -> int:
    # 실습 1. 공백을 기준으로 단어 수를 센다.
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("line", nargs="?", default="두 단어")
    # 실습 2. --label 플래그를 설정하고 참일 때 '단어 수: '를 붙인다.
    args = parser.parse_args(argv)
    print(count_words(args.line))
    return 0


# 실습 3. 직접 실행할 때만 main을 호출하고 결과를 종료 코드로 전달한다.
