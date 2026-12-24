# 10. 공용체와 열거형

## 학습 목표

- 열거형 상수를 메시지 종류로 사용하고 종류마다 사용할 공용체 멤버를 정한다.
- 생성 함수에서 태그와 멤버를 함께 설정하고, 읽기 함수에서 태그를 확인한다.
- 읽기 요청이 거절된 뒤 출력 인자가 기존 값을 유지하는지 검증한다.

## 핵심 개념

공용체(`union`)의 멤버는 저장 공간을 공유한다. 예제의 `struct Message`는 그 공간에 어떤 값을 저장했는지 나타내는 `enum MessageKind` 태그를 별도로 둔다. C가 태그를 자동으로 갱신하지 않으므로 생성 함수가 태그와 멤버를 한 쌍으로 설정한다.

| 태그 | 생성 방식 | 읽는 멤버 |
|---|---|---|
| `MESSAGE_COUNT` | `make_count(12)` | `data.count` |
| `MESSAGE_MARKER` | `make_marker("R")` | `data.marker` |
| `MESSAGE_EMPTY` | `.kind = MESSAGE_EMPTY`로 초기화 | 읽는 멤버 없음 |

`make_marker`가 저장하는 것은 문자열의 주소다. 이 예제는 수명이 프로그램 실행 전체인 문자열 리터럴을 넘긴다. 일반 호출도 `show_message`가 읽는 동안 널 문자로 끝나는 문자열이 유효하도록 보장해야 한다.

## 실행 예제

첫 번째 `read_count`가 `12`를 기록한 뒤 메시지가 문자열로 교체된다. 두 번째 `read_count`가 내보내는 상태와 `result`의 값을 먼저 적어 보자.

```c
--8<-- "examples/c/10.c"
```

저장소 루트에서 실행한다.

```bash
lab_dir=$(mktemp -d)
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wswitch-enum examples/c/10.c -o "$lab_dir/message"
"$lab_dir/message"
```

예상 출력

```text
--8<-- "examples/c/expected/10.txt"
```

`show_message`는 태그에 맞는 분기에서만 대응 멤버를 읽으며, 빈 메시지는 공용체에 접근하지 않는다. `read_count`는 문자열의 태그를 보고 `data.count`를 읽기 전에 반환한다. 이때 호출자가 보관한 `result`는 `12`로 남는다.

## 시스템 및 CPU 관점

공용체의 크기는 각 멤버를 수용할 수 있어야 하며 정렬과 패딩도 고려된다. 태그는 바깥 구조체의 별도 멤버다. 예제는 구조체 크기, enum의 표현 크기, 멤버 오프셋을 출력에 사용하지 않는다.

## 실습 및 해설

1. **종류를 유지하고 값만 바꾼다.** `cp examples/c/10.c "$lab_dir/message-lab.c"`로 복사한다. `make_count(12)`를 `make_count(-3)`으로, `make_marker("R")`을 `make_marker("WAIT")`로 바꾼다. 위 명령의 소스 경로를 사본으로 바꾸어 실행한다. 첫 번째 읽기는 `-3`을 저장하고, 문자열 출력은 `marker: WAIT`다. 두 번째 읽기는 여전히 거절되고 결과에는 `-3`이 남는다.
2. **빈 메시지를 정수 읽기에 넘긴다.** 같은 사본에서 `show_message(&empty);` 다음에 아래 두 줄을 넣는다. 추가 출력에서 반환 상태와 결과를 예측한 뒤 다시 실행한다.

    ```c
    accepted = read_count(&empty, &result);
    printf("empty as count: %s, result=%d\n", accepted ? "ok" : "rejected", result);
    ```

    추가 출력은 `empty as count: rejected, result=-3`이다. 빈 메시지와 문자열 메시지는 둘 다 `MESSAGE_COUNT` 검사를 통과하지 못한다.

## 참고 자료

- [C17 투표 초안 N2176 §6.5.2.3, §6.7.2.1, §6.7.2.2, §6.7.9](https://www.cs.hunter.cuny.edu/~sweiss/resources/c17_draft_standard.pdf)
- [C 언어 레퍼런스](https://en.cppreference.com/w/c/language.html)

## 심화 교재: 공용체와 태그 기반 표현

공용체의 다른 멤버를 읽으면 C17에서는 저장된 객체 표현을 그 멤버 타입으로 재해석할 수 있다. 그 표현이 해당 타입의 값을 나타내지 않을 가능성도 있다. 이 예제의 계약은 생성할 때 선택한 멤버만 읽고, 다른 타입을 요청하면 상태로 실패를 알리는 것이다.

C++20에서는 수명이 시작된 활성 멤버를 읽는 것이 원칙이며, 표준 레이아웃 공용체의 표준 레이아웃 구조체 멤버가 공유하는 공통 초기 부분을 읽는 경우처럼 별도로 허용된 예외가 있다. [N4861 [class.union]](https://timsong-cpp.github.io/cppwp/n4861/class.union) · [N4861 [class.mem]](https://timsong-cpp.github.io/cppwp/n4861/class.mem)

### 독립 컴파일러 실험

Linux GCC에서 정상 읽기와 다른 종류의 읽기 거절을 함께 확인한다. 마지막 명령은 출력이 기대와 같으면 아무것도 출력하지 않는다.

```bash
cc -std=c17 -Wall -Wextra -Werror -pedantic -Wswitch-enum -O2 -g \
  -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie \
  examples/c/10.c -o "$lab_dir/message-sanitized"
"$lab_dir/message-sanitized" > "$lab_dir/message.txt"
diff -u examples/c/expected/10.txt "$lab_dir/message.txt"
```

### 난이도별 실습 및 해설

**문자열 메시지를 정수 메시지로 다시 교체한다.** 사본을 원본으로 되돌리고, 두 번째 `read count` 출력과 `empty` 선언 사이에 아래 코드를 넣는다. 정수 읽기가 다시 성공하는 시점을 예측하고 빌드한다.

```c
    message = make_count(25);
    show_message(&message);
    accepted = read_count(&message, &result);
    printf("read after replacement: %s, result=%d\n", accepted ? "ok" : "rejected", result);
```

`empty` 줄 직전에 `count: 25`와 `read after replacement: ok, result=25`가 출력된다. 구조체 대입으로 태그와 데이터가 함께 교체되고, 이제 `read_count`가 `data.count`를 읽을 수 있다.
