#include <iostream>
#include <string>

struct Notice {
    int number;

    int id() const { return number; }
};

struct PriorityNotice : Notice {
    int priority;
};

struct ImportedNotice {
    int external_number;

    int id() const { return external_number; }
};

template <typename T>
struct NoticePair {
    T first;
    T second;
};

template <typename T>
std::string format_pair(const T& first, const T& second) {
    return std::to_string(first.id()) + ", " + std::to_string(second.id());
}

int main() {
    const NoticePair<Notice> local{{7}, {9}};
    const NoticePair<ImportedNotice> imported{{21}, {24}};
    const PriorityNotice urgent{{12}, 1};

    std::cout << "local: " << format_pair(local.first, local.second) << '\n';
    std::cout << "imported: " << format_pair(imported.first, imported.second) << '\n';
    std::cout << "explicit: " << format_pair<Notice>(local.first, urgent) << '\n';
}
