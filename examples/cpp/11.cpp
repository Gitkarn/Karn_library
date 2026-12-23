#include <iostream>
#include <stdexcept>

struct Trace {
    const char* name;

    explicit Trace(const char* label) : name(label) {
        std::cout << "acquire " << name << '\n';
    }

    ~Trace() {
        std::cout << "release " << name << '\n';
    }
};

struct Download {
    Trace connection{"connection"};
    Trace request{"request"};

    explicit Download(bool fail) {
        if (fail) {
            throw std::runtime_error{"download setup failed"};
        }
        std::cout << "ready\n";
    }

    ~Download() {
        std::cout << "finish download\n";
    }
};

void run(bool fail) {
    try {
        Download download{fail};
        std::cout << "return\n";
        return;
    } catch (const std::runtime_error&) {
        std::cout << "caught\n";
    }
}

int main() {
    std::cout << "[normal]\n";
    run(false);
    std::cout << "[setup failure]\n";
    run(true);
}
