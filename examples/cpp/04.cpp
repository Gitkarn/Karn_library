#include <iostream>

int choose(int value) {
    std::cout << "int: ";
    return value;
}

double choose(double value) {
    std::cout << "double: ";
    return value;
}

int main() {
    const int whole = choose(3);
    std::cout << whole << '\n';

    const double fraction = choose(3.5);
    std::cout << fraction << '\n';

    const short small = 2;
    const int promoted = choose(small);
    std::cout << promoted << '\n';
}
