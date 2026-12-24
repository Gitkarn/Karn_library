#include <algorithm>
#include <concepts>
#include <iostream>
#include <iterator>
#include <ranges>
#include <string_view>
#include <vector>

struct Reading {
    int value;
};

// A temporary vector is destroyed at the end of the full expression.
static_assert(std::same_as<
    decltype(std::ranges::find(std::vector<int>{10, 20}, 20)),
    std::ranges::dangling>);

void print_values(std::string_view label, std::ranges::input_range auto&& values) {
    std::cout << label;
    for (int value : values) {
        std::cout << ' ' << value;
    }
    std::cout << '\n';
}

int main() {
    std::vector<int> snapshot;
    {
        std::vector<Reading> readings{{10}, {21}, {33}};
        auto match = std::ranges::find(readings, 21, &Reading::value);
        static_assert(std::same_as<decltype(match), std::vector<Reading>::iterator>);
        if (match != readings.end()) {
            std::cout << "found: " << match->value << '\n';
        }

        const int minimum = 40;
        auto calibrated = readings | std::views::transform([](const Reading& reading) {
            return reading.value * 2;
        });
        auto keep = [minimum](int value) { return value >= minimum; };
        auto selected = calibrated | std::views::filter(keep);

        std::ranges::copy(selected, std::back_inserter(snapshot));
        print_values("view before:", calibrated);
        print_values("snapshot before:", snapshot);

        readings[1].value = 25;
        print_values("view after:", calibrated);
        auto selected_now = calibrated | std::views::filter(keep);
        print_values("selected after:", selected_now);
    }
    print_values("snapshot after source scope:", snapshot);
}
