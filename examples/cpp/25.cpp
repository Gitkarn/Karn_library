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
    std::vector<int> v{1,2,3,4}; for(int x:v|std::views::filter([](int x){return x%2==0;})) std::cout<<x;
    return 0;
}
