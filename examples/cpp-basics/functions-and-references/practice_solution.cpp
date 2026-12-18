#include <iostream>
#include <string>

void clamp_in_place(int& value, int low, int high) {
    if (value < low) {
        value = low;
    } else if (value > high) {
        value = high;
    }
}

std::string repeat_tag(const std::string& text, int times = 2) {
    std::string result;
    for (int i = 0; i < times; ++i) {
        if (i > 0) {
            result += ' ';
        }
        result += "[" + text + "]";
    }
    return result;
}

int area(int side) {
    return side * side;
}

int area(int width, int height) {
    return width * height;
}

int main() {
    int level = 120;
    clamp_in_place(level, 0, 100);
    std::cout << "보정된 레벨: " << level << "\n";

    std::string tag = "C++";
    std::cout << repeat_tag(tag) << "\n";
    std::cout << repeat_tag(tag, 3) << "\n";

    std::cout << "정사각형 넓이: " << area(5) << "\n";
    std::cout << "직사각형 넓이: " << area(4, 6) << "\n";
    return 0;
}
