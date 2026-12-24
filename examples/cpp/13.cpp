#include <iostream>
#include <memory>
#include <type_traits>
#include <vector>

struct Trace {
    Trace() { std::cout << "default constructor\n"; }
    Trace(const Trace&) { std::cout << "copy constructor\n"; }
    Trace& operator=(const Trace&) {
        std::cout << "copy assignment\n";
        return *this;
    }
};

void by_value(Trace) { std::cout << "value parameter\n"; }
void by_reference(const Trace&) { std::cout << "reference parameter\n"; }

Trace make_trace() {
    return Trace{};
}

struct Scores {
    std::vector<int> values;
};

struct Exclusive {
    std::unique_ptr<int> value;
};

static_assert(std::is_copy_constructible_v<Scores>);
static_assert(std::is_copy_assignable_v<Scores>);
static_assert(!std::is_copy_constructible_v<Exclusive>);
static_assert(!std::is_copy_assignable_v<Exclusive>);

int main() {
    std::cout << "[original]\n";
    Trace a;
    std::cout << "[Trace b = a]\n";
    [[maybe_unused]] Trace b = a;
    std::cout << "[Trace c{a}]\n";
    Trace c{a};
    std::cout << "[c = a]\n";
    c = a;
    std::cout << "[by_value(a)]\n";
    by_value(a);
    std::cout << "[by_reference(a)]\n";
    by_reference(a);
    std::cout << "[return Trace{}]\n";
    [[maybe_unused]] Trace result = make_trace();

    Scores original{{1, 2}};
    Scores copy = original;
    copy.values[0] = 9;
    std::cout << "values: " << original.values[0] << ' ' << copy.values[0] << '\n';

    int first = 10;
    int second = 20;
    std::vector<int*> borrowed{&first};
    auto aliases = borrowed;
    *aliases[0] = 30;
    std::cout << "shared target: " << *borrowed[0] << ' ' << *aliases[0] << '\n';
    aliases[0] = &second;
    std::cout << "separate slots: " << *borrowed[0] << ' ' << *aliases[0] << '\n';
}
