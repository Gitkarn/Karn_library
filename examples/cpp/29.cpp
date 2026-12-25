#include <charconv>
#include <iostream>
#include <string_view>
#include <system_error>

long sum_squares(int limit) {
    long sum = 0;
    for (int value = 0; value < limit; ++value) {
        sum += static_cast<long>(value) * value;
    }
    return sum;
}

int main(int argc, char* argv[]) {
    int limit = 5;
    if (argc == 2) {
        const std::string_view input{argv[1]};
        const auto [end, error] = std::from_chars(input.data(), input.data() + input.size(), limit);
        if (error != std::errc{} || end != input.data() + input.size() || limit < 0 || limit > 100) {
            std::cerr << "expected an integer from 0 to 100\n";
            return 1;
        }
    } else if (argc != 1) {
        std::cerr << "expected at most one argument\n";
        return 1;
    }

    const long result = sum_squares(limit);
    std::cout << "sum=" << result << '\n';
}
