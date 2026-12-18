#include <iomanip>
#include <iostream>
#include <string>

int main() {
    int pages = 0;
    double hours = 0.0;
    std::string title;

    if (!(std::cin >> pages >> hours)) {
        std::cout << "입력 형식 오류\n";
        return 1;
    }
    if (!std::getline(std::cin >> std::ws, title)) {
        std::cout << "제목 입력 오류\n";
        return 1;
    }

    auto rate = pages / hours;
    std::cout << std::fixed << std::setprecision(1);
    std::cout << "도서: " << title << " (" << pages << "쪽, " << hours << "시간)\n";
    std::cout << std::setprecision(2);
    std::cout << "읽기 속도: " << rate << "쪽/시간\n";
    return 0;
}
