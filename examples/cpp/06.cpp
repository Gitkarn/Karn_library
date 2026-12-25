#include <cstddef>
#include <iostream>

void show_at(const int* data, std::size_t length, std::size_t index) {
    std::cout << "index " << index << ": ";
    if (data == nullptr || index >= length) {
        std::cout << "unavailable\n";
        return;
    }
    std::cout << data[index] << '\n';
}

int main() {
    const int values[] = {7, 11, 15};
    const std::size_t length = sizeof values / sizeof values[0];
    const int* selected = nullptr;

    show_at(selected, 0, 0);
    selected = values;
    show_at(selected, length, 0);
    show_at(selected, length, length - 1);
    show_at(selected, length, length);
}
