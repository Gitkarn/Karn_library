#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    v.push_back(4);
    assert(v.size() == 4);
    assert(v.at(3) == 4);

    bool threw = false;
    try {
        (void)v.at(4);
    } catch (const std::out_of_range&) {
        threw = true;
    }
    assert(threw);

    std::array<int, 2> a = {10, 20};
    assert(a.size() == 2);
    assert(a[0] == 10);

    std::map<std::string, int> m = {{"a", 1}};
    assert(!m.contains("b"));
    assert(m.size() == 1);

    // operator[]는 없는 키를 기본값(0)으로 삽입한다.
    assert(m["b"] == 0);
    assert(m.size() == 2);

    std::cout << "ok\n";
    return 0;
}
