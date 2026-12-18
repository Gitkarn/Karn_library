#include <cassert>
#include <iostream>
#include <string>

struct Pair {
    int first = 1;
    int second = 2;
};

class Counter {
public:
    explicit Counter(int start = 0) : value_(start >= 0 ? start : 0) {}

    void increment() { ++value_; }
    int value() const { return value_; }

private:
    int value_;
};

int read_value(const Counter& c) {
    return c.value();
}

int main() {
    Pair p;
    assert(p.first == 1 && p.second == 2);

    Counter c(-5);
    assert(read_value(c) == 0);
    c.increment();
    assert(read_value(c) == 1);

    std::cout << "ok\n";
    return 0;
}
