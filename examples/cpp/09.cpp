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
    class Counter{int n=0; public: void inc(){++n;} int get()const{return n;}}; Counter c; c.inc(); std::cout<<c.get();
    return 0;
}
