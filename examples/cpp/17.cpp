#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <memory>
#include <utility>
#include <concepts>
#include <algorithm>
#include <iterator>
#include <stdexcept>
#include <ranges>
#include <thread>
#include <atomic>
#include <numeric>
#include <chrono>

int main() {
    struct B{virtual int f(){return 1;} virtual ~B()=default;}; struct D:B{int f()override{return 2;}}; D d; B& b=d; std::cout<<b.f();
    return 0;
}
