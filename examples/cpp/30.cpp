#include <algorithm>
#include <charconv>
#include <chrono>
#include <iostream>
#include <numeric>
#include <random>
#include <string_view>
#include <system_error>
#include <vector>

using Clock = std::chrono::steady_clock;

struct Sample {
    Clock::duration copy;
    Clock::duration sort;
    Clock::duration sum;
    Clock::duration core;
    Clock::duration copy_through_sum;
};

auto median_ns(std::vector<Sample> samples, Clock::duration Sample::*field) {
    const auto middle = samples.begin() + samples.size() / 2;
    std::ranges::nth_element(samples, middle, {}, field);
    return std::chrono::duration_cast<std::chrono::nanoseconds>((*middle).*field).count();
}

int main(int argc, char* argv[]) {
    const std::string_view mode = argc > 1 ? argv[1] : "sort";
    const bool sort_first = mode == "sort";
    const bool stages = argc == 4 && std::string_view{argv[3]} == "stages";
    int repetitions = 7;
    if (argc >= 3) {
        const std::string_view input{argv[2]};
        const auto [end, error] = std::from_chars(input.data(), input.data() + input.size(), repetitions);
        if (error != std::errc{} || end != input.data() + input.size()
            || repetitions < 3 || repetitions > 9999 || repetitions % 2 == 0) {
            std::cerr << "expected an odd sample count from 3 to 9999\n";
            return 1;
        }
    }
    if ((!sort_first && mode != "sum") || argc > 4 || (argc == 4 && !stages)) {
        std::cerr << "usage: profile [sort|sum [samples [stages]]]\n";
        return 1;
    }

    std::vector<int> input;
    input.reserve(10000);
    for (int value = 1; value <= 5000; ++value) {
        input.push_back(1 + value);
        input.push_back(1 - value);
    }
    std::mt19937 engine{42};
    std::shuffle(input.begin(), input.end(), engine);
    std::vector<int> working(input.size());
    std::vector<Sample> samples;
    samples.reserve(repetitions);
    constexpr long long expected = 10000;
    long long result = 0;

    for (int run = 0; run <= repetitions; ++run) {
        const auto before_copy = stages ? Clock::now() : Clock::time_point{};
        std::copy(input.begin(), input.end(), working.begin());
        const auto start = Clock::now();
        if (sort_first) {
            std::sort(working.begin(), working.end());
        }
        const auto after_sort = stages && sort_first ? Clock::now() : start;
        result = std::accumulate(working.begin(), working.end(), 0LL);
        const auto finish = Clock::now();

        if (result != expected) {
            std::cerr << "unexpected sum\n";
            return 1;
        }
        if (run == 0) {
            continue;  // Warmup
        }

        Sample sample{{}, {}, {}, finish - start, {}};
        if (stages) {
            sample.copy = start - before_copy;
            sample.sort = after_sort - start;
            sample.sum = finish - after_sort;
            sample.copy_through_sum = finish - before_copy;
        }
        samples.push_back(sample);
    }

    std::cout << result << ' ' << median_ns(samples, &Sample::core);
    if (stages) {
        std::cout << " copy_ns=" << median_ns(samples, &Sample::copy)
                  << " sort_ns=" << median_ns(samples, &Sample::sort)
                  << " sum_ns=" << median_ns(samples, &Sample::sum)
                  << " copy_through_sum_ns=" << median_ns(samples, &Sample::copy_through_sum)
                  << '\n';
    }
}
