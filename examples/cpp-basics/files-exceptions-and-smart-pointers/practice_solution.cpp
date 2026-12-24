#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>

int check_positive(int n) {
    if (n < 0) {
        throw std::runtime_error("negative value");
    }
    return n;
}

int main() {
    const auto path =
        std::filesystem::temp_directory_path() / "cpp_basics_07_practice.txt";

    {
        std::ofstream out(path);
        if (!out) {
            std::cerr << "open failed\n";
            return 1;
        }
        out << "hello\n";
        out.close();
        if (!out) {
            std::cerr << "write or close failed\n";
            return 1;
        }
    }
    {
        std::ifstream in(path);
        std::string line;
        if (std::getline(in, line)) {
            std::cout << "file: " << line << '\n';
        }
    }
    std::filesystem::remove(path);

    try {
        std::cout << check_positive(-1) << '\n';
    } catch (const std::exception& e) {
        std::cout << "error: " << e.what() << '\n';
    }

    auto a = std::make_unique<std::string>("smart");
    auto b = std::move(a);
    std::cout << "moved: " << (a == nullptr ? "ok" : "no")
              << ", value: " << *b << '\n';
    return 0;
}
