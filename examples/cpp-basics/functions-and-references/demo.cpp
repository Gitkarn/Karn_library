#include <cstddef>
#include <iostream>
#include <string>

void add_bonus_by_value(int score, int bonus) {
    score += bonus;
    (void)score;
}

void add_bonus_by_ref(int& score, int bonus) {
    score += bonus;
}

std::string make_badge(const std::string& name, int stars = 1) {
    return name + " [" + std::string(static_cast<std::size_t>(stars), '*') + "]";
}

void show(int value) {
    std::cout << "정수: " << value << "\n";
}

void show(double value) {
    std::cout << "실수: " << value << "\n";
}

void show(const std::string& text) {
    std::cout << "문자열: " << text << "\n";
}

int main() {
    int score = 70;
    add_bonus_by_value(score, 10);
    std::cout << "값 전달 후 score: " << score << "\n";

    add_bonus_by_ref(score, 10);
    std::cout << "참조 전달 후 score: " << score << "\n";

    std::string user = "Mina";
    std::cout << make_badge(user) << "\n";
    std::cout << make_badge(user, 3) << "\n";

    show(42);
    show(3.14);
    show(user);
    return 0;
}
