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
    std::atomic<int> n{0}; {std::jthread t([&]{n.fetch_add(1,std::memory_order_relaxed);});} std::cout<<n.load();
    return 0;
}
