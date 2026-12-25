#include <iostream>

class Counter {
    unsigned count_ = 0;
    static constexpr unsigned limit_ = 2;

public:
    bool increment() {
        if (count_ >= limit_) {
            return false;
        }
        ++count_;
        return true;
    }

    unsigned get() const {
        return count_;
    }
};

unsigned read(const Counter& counter) {
    return counter.get();
}

void try_increment(Counter& counter) {
    const bool changed = counter.increment();
    std::cout << (changed ? "incremented" : "limit reached")
              << ": " << read(counter) << '\n';
}

int main() {
    Counter first;
    Counter second;

    std::cout << "start: " << read(first) << '\n';
    try_increment(first);
    try_increment(first);
    try_increment(first);
    std::cout << "second: " << read(second) << '\n';
}
