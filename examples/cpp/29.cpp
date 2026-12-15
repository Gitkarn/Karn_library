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
    std::array<int,4> a{1,2,3,4}; std::cout<<std::accumulate(a.begin(),a.end(),0);
    return 0;
}
