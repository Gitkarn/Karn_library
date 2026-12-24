#include <iostream>
#include <stdexcept>
#include <string_view>
#include <vector>

using Log = std::vector<int>;

enum class FailAfter { never, first, second };

void append_pair(Log& log, FailAfter failure) {
    log.push_back(20);
    if (failure == FailAfter::first) {
        throw std::runtime_error("after first append");
    }

    log.push_back(30);
    if (failure == FailAfter::second) {
        throw std::runtime_error("after second append");
    }
}

void append_pair_staged(Log& log, FailAfter failure) {
    Log staged = log;
    append_pair(staged, failure);
    static_assert(noexcept(log.swap(staged)));
    log.swap(staged);
}

void print_log(std::string_view label, const Log& log) {
    std::cout << label;
    for (int id : log) {
        std::cout << ' ' << id;
    }
    std::cout << '\n';
}

void run_case(std::string_view label, void (*update)(Log&, FailAfter), FailAfter failure) {
    Log log{10};
    std::cout << label << '\n';
    print_log("  before:", log);
    try {
        update(log, failure);
    } catch (const std::exception& error) {
        std::cout << "  caught: " << error.what() << '\n';
    }
    print_log("  after:", log);
}

int main() {
    run_case("direct / injected failure", append_pair, FailAfter::first);
    run_case("staged / injected failure", append_pair_staged, FailAfter::first);
    run_case("staged / success", append_pair_staged, FailAfter::never);
}
