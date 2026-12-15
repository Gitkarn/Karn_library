#include <iostream>
int main() {
    int x{10};
    int& ref{x};
    const int& view{x};
    ref = 20;
    std::cout << view << '\n';
}
