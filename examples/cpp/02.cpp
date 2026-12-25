#include <array>
#include <iostream>

constexpr unsigned square(unsigned value) {
    return value * value;
}

consteval unsigned checked_size(unsigned side) {
    return square(side);
}

constinit unsigned visits = 0;

int main(int argc, char*[]) {
    unsigned side = argc > 1 ? 5u : 4u;
    const unsigned& read_only = side;
    const unsigned measured = square(read_only);
    ++side;
    std::cout << "const snapshot and view: " << measured << ' ' << read_only << '\n';

    constexpr unsigned fixed = square(4u);
    static_assert(fixed == 16u);
    std::array<int, checked_size(2u)> slots{};
    std::cout << "constexpr result and slots: " << fixed << ' ' << slots.size() << '\n';

    ++visits;
    std::cout << "constinit counter: " << visits << '\n';
}
