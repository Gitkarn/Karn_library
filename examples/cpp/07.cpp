#include <iostream>

namespace settings {
constexpr int value = 9;
}

int main() {
    int value = 1;
    {
        int value = 2;
        std::cout << "inner: " << value << '\n';
        std::cout << "qualified: " << settings::value << '\n';
    }
    std::cout << "outer: " << value << '\n';
}
