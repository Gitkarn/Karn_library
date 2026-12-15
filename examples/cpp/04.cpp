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
    struct F{int operator()(int x){return x;} double operator()(double x){return x;}}; std::cout<<F{}(3);
    return 0;
}
