#include <cassert>
#include <iostream>
#include <string>

void inc_val(int x) {
    ++x;
    (void)x;
}

void inc_ref(int& x) {
    ++x;
}

int add_with_default(int a, int b = 10) {
    return a + b;
}

int doubled(int x) {
    return x * 2;
}

double doubled(double x) {
    return x * 2.0;
}

int main() {
    int n = 5;
    inc_val(n);
    assert(n == 5);
    inc_ref(n);
    assert(n == 6);

    // const T&는 임시 객체(리터럴 포함)에도 바인딩할 수 있다.
    const int& r = 42;
    assert(r == 42);

    assert(add_with_default(5) == 15);
    assert(add_with_default(5, 3) == 8);

    assert(doubled(4) == 8);
    assert(doubled(2.5) == 5.0);

    std::cout << "ok\n";
    return 0;
}
