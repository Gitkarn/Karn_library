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
    std::vector<int> v{2,3}; std::cout<<std::distance(v.begin(),v.end());
    return 0;
}
