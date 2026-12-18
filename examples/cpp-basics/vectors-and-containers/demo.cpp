#include <array>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

int main() {
    // 1. std::vector: 크기가 변하는 동적 배열
    std::vector<int> scores = {80, 90};
    scores.push_back(95);
    std::cout << "vector 크기: " << scores.size() << ", 마지막 원소: " << scores.at(2) << "\n";

    try {
        std::cout << scores.at(10) << "\n";
    } catch (const std::out_of_range&) {
        std::cout << "at(10): 범위 밖 접근을 예외로 감지\n";
    }

    // 2. std::array: 컴파일 시점 고정 크기 배열
    std::array<std::string, 3> weekdays = {"Mon", "Tue", "Wed"};
    std::cout << "array 크기: " << weekdays.size() << ", 첫 원소: " << weekdays[0] << "\n";

    // 3. std::map: 키 기준 오름차순 정렬되는 키-값 컨테이너
    std::map<std::string, int> stock = {{"apple", 3}, {"banana", 5}};
    stock["cherry"] = 2;

    if (stock.contains("apple")) {
        std::cout << "apple 재고: " << stock.at("apple") << "\n";
    }

    // 없는 키를 []로 읽으면 기본값(0)이 삽입된다.
    int missing = stock["orange"];
    std::cout << "orange 조회 후 크기: " << stock.size() << ", 값: " << missing << "\n";
    return 0;
}
