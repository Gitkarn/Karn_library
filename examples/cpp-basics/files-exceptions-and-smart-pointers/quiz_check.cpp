#include <iostream>
#include <memory>
#include <utility>

int main() {
    auto p = std::make_unique<int>(7);
    auto q = std::move(p);
    std::cout << (p == nullptr) << ' ' << *q << '\n';
    return 0;
}
