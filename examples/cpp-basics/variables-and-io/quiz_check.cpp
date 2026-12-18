#include <cassert>
#include <iostream>
#include <sstream>
#include <string>
#include <type_traits>

int main() {
    int a = 7;
    assert(a / 2 == 3);
    assert(7.0 / 2 == 3.5);

    auto x = 42;
    auto y = 3.5;
    static_assert(std::is_same_v<decltype(x), int>);
    static_assert(std::is_same_v<decltype(y), double>);

    // std::cin >> n 뒤에 바로 std::getline을 부르면 남은 '\n' 때문에 빈 문자열이 읽힌다.
    std::istringstream raw("42\nHello World\n");
    int n = 0;
    std::string line;
    raw >> n;
    std::getline(raw, line);
    assert(n == 42 && line.empty());

    // std::ws로 앞선 공백·줄바꿈을 건너뛰면 다음 줄을 정상적으로 읽는다.
    std::istringstream clean("42\nHello World\n");
    clean >> n;
    std::getline(clean >> std::ws, line);
    assert(line == "Hello World");

    // 잘못된 입력이면 스트림이 실패 상태가 된다.
    std::istringstream bad("abc");
    int v = -1;
    assert(!(bad >> v));

    std::cout << "ok\n";
    return 0;
}
