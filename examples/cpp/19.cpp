#include <concepts>
#include <iostream>
#include <string>
#include <string_view>

struct Notice {
    int number;

    int id() const { return number; }
};

struct PriorityNotice : Notice {
    int priority;

    std::string_view channel() const { return "priority"; }
};

struct ImportedNotice {
    int external_number;

    int id() const { return external_number; }
};

template <typename T>
concept NumberedNotice = requires(const T& notice) {
    { notice.id() } -> std::same_as<int>;
};

template <typename T>
concept LabeledNotice = NumberedNotice<T> && requires(const T& notice) {
    { notice.channel() } -> std::same_as<std::string_view>;
};

template <NumberedNotice T>
std::string format_ids(const T& first, const T& second) {
    return std::to_string(first.id()) + ", " + std::to_string(second.id());
}

template <typename T>
    requires NumberedNotice<T>
std::string format_pair(const T& first, const T& second) {
    return format_ids(first, second);
}

template <LabeledNotice T>
std::string format_pair(const T& first, const T& second) {
    return std::string(first.channel()) + '/' + std::string(second.channel())
        + ": " + format_ids(first, second);
}

static_assert(NumberedNotice<ImportedNotice>);
static_assert(!LabeledNotice<ImportedNotice>);
static_assert(LabeledNotice<PriorityNotice>);

int main() {
    std::cout << "local: " << format_pair(Notice{7}, Notice{9}) << '\n';
    std::cout << "imported: " << format_pair(ImportedNotice{21}, ImportedNotice{24}) << '\n';
    std::cout << format_pair(PriorityNotice{{12}, 1}, PriorityNotice{{15}, 2}) << '\n';
}
