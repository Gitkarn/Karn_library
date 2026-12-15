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
    int data=0; std::atomic<bool> ready{false}; std::jthread t([&]{data=42;ready.store(true,std::memory_order_release);}); while(!ready.load(std::memory_order_acquire)) std::this_thread::yield(); std::cout<<data;
    return 0;
}
