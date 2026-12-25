#include <iostream>

unsigned next_value(unsigned value) {
    ++value;
    return value;
}

void increase(unsigned& value) {
    ++value;
}

int main() {
    unsigned score = 3u;

    const unsigned result = next_value(score);
    std::cout << "by value: returned=" << result << " score=" << score << '\n';

    increase(score);
    std::cout << "by reference: score=" << score << '\n';
}
