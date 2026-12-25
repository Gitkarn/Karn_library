#include <iostream>
#include <type_traits>

int main() {
    int count{10};
    int zero{};
    double input{3.5};
    int converted = input;
    std::cout << "initial: " << count << ' ' << zero << ' ' << converted << '\n';

    const int limit{20};
    auto copy = limit;
    auto& read_only = limit;
    static_assert(std::is_same_v<decltype(copy), int>);
    static_assert(std::is_same_v<decltype(read_only), const int&>);
    copy = 21;
    std::cout << "const and copy: " << read_only << ' ' << copy << '\n';

    auto snapshot = count;
    auto& alias = count;
    decltype(auto) another_snapshot = count;
    decltype(auto) another_alias = (count);
    static_assert(std::is_same_v<decltype(another_snapshot), int>);
    static_assert(std::is_same_v<decltype(another_alias), int&>);

    alias = 11;
    another_alias = 12;
    std::cout << "count and snapshots: " << count << ' ' << snapshot << ' '
              << another_snapshot << '\n';
}
