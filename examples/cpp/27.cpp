#include <atomic>
#include <barrier>
#include <iostream>
#include <thread>

int main() {
    std::atomic<int> split_count{0};
    std::barrier both_loaded{2};
    const auto split_increment = [&] {
        const int previous = split_count.load(std::memory_order_relaxed);
        both_loaded.arrive_and_wait();
        split_count.store(previous + 1, std::memory_order_relaxed);
    };

    std::thread split_worker(split_increment);
    split_increment();
    split_worker.join();

    constexpr int increments_per_thread = 1000;
    std::atomic<int> rmw_count{0};
    const auto count_events = [&] {
        for (int i = 0; i < increments_per_thread; ++i) {
            rmw_count.fetch_add(1, std::memory_order_relaxed);
        }
    };

    std::thread rmw_worker(count_events);
    count_events();
    rmw_worker.join();

    std::cout << "load + store (2 attempts): "
              << split_count.load(std::memory_order_relaxed) << '\n';
    std::cout << "fetch_add (2 x " << increments_per_thread << " attempts): "
              << rmw_count.load(std::memory_order_relaxed) << '\n';
}
