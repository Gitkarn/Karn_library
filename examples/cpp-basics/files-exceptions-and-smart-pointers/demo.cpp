#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>

int divide(int a, int b) {
    if (b == 0) {
        throw std::invalid_argument("divisor must not be zero");
    }
    return a / b;
}

int main() {
    const auto path =
        std::filesystem::temp_directory_path() / "cpp_basics_07_demo.txt";

    {
        std::ofstream out(path);
        if (!out) {
            std::cerr << "open failed\n";
            return 1;
        }
        out << "C++20\n" << "RAII\n";
    }

    {
        std::ifstream in(path);
        std::string line;
        while (std::getline(in, line)) {
            std::cout << "line: " << line << '\n';
        }
    }
    std::filesystem::remove(path);

    try {
        int ok = divide(10, 2);
        std::cout << "div: " << ok << '\n';
        int bad = divide(10, 0);
        std::cout << "div: " << bad << '\n';
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';
    }

    auto p = std::make_unique<int>(42);
    auto q = std::move(p);
    std::cout << "p_null: " << (p == nullptr ? "yes" : "no")
              << ", *q: " << *q << '\n';
    return 0;
}
