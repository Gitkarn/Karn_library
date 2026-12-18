#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <utility>

int main() {
    const auto path =
        std::filesystem::temp_directory_path() / "cpp_basics_07_practice.txt";

    // TODO 1: std::ofstream으로 path에 "hello"를 쓰고, std::ifstream으로 읽어 출력한 뒤 삭제하세요.
    // TODO 2: 음수 입력 시 std::runtime_error를 던지고 const std::exception&로 잡으세요.
    // TODO 3: std::make_unique<std::string>("smart")를 만들고 std::move로 소유권을 옮겨 출력하세요.
    std::cout << "temp ready: " << path.filename().string() << '\n';
    return 0;
}
