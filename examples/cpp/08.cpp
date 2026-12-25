#include <iostream>
#include <string>

struct Trace {
    const char* name;

    ~Trace() {
        std::cout << "leaving: " << name << '\n';
    }
};

std::string make_label() {
    std::string local = "alive";
    return local;
}

int main() {
    const Trace outer{"outer"};
    const std::string label = make_label();

    {
        const Trace inner{"inner"};
        std::cout << "inside: " << label << '\n';
    }

    std::cout << "after block: " << label << '\n';
}
