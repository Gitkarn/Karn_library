#include <iostream>

unsigned record(const char* member, unsigned value) {
    std::cout << "init " << member << ": " << value << '\n';
    return value;
}

class Reading {
    const unsigned base_;
    unsigned total_;

public:
    explicit Reading(unsigned input)
        : base_{record("base", input)}, total_{record("total", base_ + 1u)} {
        std::cout << "constructor body\n";
    }

    unsigned base() const {
        return base_;
    }

    unsigned total() const {
        return total_;
    }
};

int main() {
    const Reading reading{3u};
    std::cout << "reading: " << reading.base() << ", " << reading.total() << '\n';
}
