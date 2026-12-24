#include <iostream>
#include <memory>
#include <utility>
#include <vector>

struct Trace {
    int value;

    explicit Trace(int number) : value{number} {}

    Trace(const Trace& source) : value{source.value} {
        std::cout << "copy constructor\n";
    }

    Trace(Trace&& source) : value{std::exchange(source.value, -1)} {
        std::cout << "move constructor\n";
    }

    Trace& operator=(const Trace& source) {
        value = source.value;
        std::cout << "copy assignment\n";
        return *this;
    }

    Trace& operator=(Trace&& source) {
        if (this != &source) {
            value = std::exchange(source.value, -1);
        }
        std::cout << "move assignment\n";
        return *this;
    }
};

int main() {
    Trace source{7};
    Trace&& named = std::move(source);
    std::cout << "after binding: " << source.value << '\n';

    std::cout << "from named reference\n";
    Trace copied = named;
    std::cout << "values: " << copied.value << ' ' << source.value << '\n';

    std::cout << "initialize from std::move\n";
    Trace moved = std::move(named);
    std::cout << "values: " << moved.value << ' ' << source.value << '\n';

    std::cout << "assign from std::move\n";
    copied = std::move(moved);
    std::cout << "values: " << copied.value << ' ' << moved.value << '\n';

    const Trace fixed{9};
    std::cout << "from const\n";
    Trace copied_const = std::move(fixed);
    copied_const = std::move(fixed);
    std::cout << "values: " << copied_const.value << ' ' << fixed.value << '\n';

    auto owner = std::make_unique<int>(42);
    auto next = std::move(owner);
    std::cout << std::boolalpha << "unique_ptr after construction: "
              << (owner == nullptr) << ' ' << *next << '\n';

    auto last = std::make_unique<int>(99);
    last = std::move(next);
    std::cout << "unique_ptr after assignment: "
              << (next == nullptr) << ' ' << *last << '\n';

    std::vector<int> values{1, 2};
    auto received = std::move(values);
    values.clear();
    values.push_back(3);
    std::cout << "vector received and reused: "
              << received[0] << ' ' << received[1] << ' ' << values[0] << '\n';
}
