#include <iomanip>
#include <iostream>
#include <string>

int main() {
    int count = 0;
    double unit_price = 0.0;
    std::string item;

    std::cout << "수량 단가 입력: ";
    if (!(std::cin >> count >> unit_price)) {
        std::cout << "숫자 입력 형식 오류\n";
        return 1;
    }
    std::cout << "품목 이름 입력: ";
    if (!std::getline(std::cin >> std::ws, item)) {
        std::cout << "문자열 입력 오류\n";
        return 1;
    }

    auto total = count * unit_price;
    std::cout << std::fixed << std::setprecision(2);
    std::cout << "품목: " << item << ", 수량: " << count << "\n";
    std::cout << "합계: " << total << "\n";
    return 0;
}
