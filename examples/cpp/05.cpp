#include <iostream>

int make_score() {
    return 9;
}

int main() {
    int first = 1;
    int second = 2;
    int& alias = first;
    const int& view = first;

    alias = second;
    std::cout << "assigned: first=" << first << " second=" << second << '\n';

    second = 4;
    std::cout << "after second changes: alias=" << alias << " second=" << second << '\n';

    first = 6;
    std::cout << "after first changes: view=" << view << '\n';

    const int& temporary = make_score();
    std::cout << "direct binding: " << temporary << '\n';
}
