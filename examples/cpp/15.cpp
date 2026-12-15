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
    auto p=std::make_shared<int>(7); std::weak_ptr<int> w=p; if(auto q=w.lock()) std::cout<<*q;
    return 0;
}
