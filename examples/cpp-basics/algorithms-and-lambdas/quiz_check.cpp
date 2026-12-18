#include <iostream>

int main() {
    int x = 10;
    auto by_val = [x]() { return x; };
    auto by_ref = [&x]() { return x; };
    x = 25;
    std::cout << by_val() << ' ' << by_ref() << '\n';
    return 0;
}
