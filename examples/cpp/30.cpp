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
    auto a=std::chrono::steady_clock::now(); std::vector<int> v(10000,1); auto s=std::accumulate(v.begin(),v.end(),0); auto b=std::chrono::steady_clock::now(); std::cout<<s<<' '<<std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
    return 0;
}
