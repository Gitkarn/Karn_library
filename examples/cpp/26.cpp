#include <iostream>
#include <mutex>
#include <thread>

int main() {
    int batch_size = 3;
    int completed = 0;
    std::thread worker([batch_size, &completed] {
        completed = batch_size;
    });
    worker.join();
    std::cout << "first batch: " << completed << '\n';

    int total = 0;
    std::mutex total_mutex;
    const auto record = [&total, &total_mutex](int count) {
        for (int i = 0; i < count; ++i) {
            const std::lock_guard lock(total_mutex);
            ++total;
        }
    };

    {
        std::jthread first(record, 3);
        std::jthread second(record, 5);
    }
    std::cout << "two batches: " << total << '\n';
}
