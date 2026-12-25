#include <atomic>
#include <cstdlib>
#include <iostream>
#include <system_error>
#include <thread>

enum class State { pending, ready, failed };

struct Result {
    int completed;
    int rejected;
};

void run_publication(bool input_valid) {
    Result published{};
    std::atomic<State> state{State::pending};
    Result received{};
    State observed = State::pending;

    std::jthread publisher([&] {
        if (input_valid) {
            published = {42, 3};
        }
        state.store(input_valid ? State::ready : State::failed,
                    std::memory_order_release);
        state.notify_one();
    });

    std::jthread consumer([&] {
        state.wait(State::pending, std::memory_order_relaxed);
        observed = state.load(std::memory_order_acquire);
        if (observed == State::ready) {
            received = published;
        }
    });

    consumer.join();
    publisher.join();

    if (observed == State::ready) {
        std::cout << "published: completed=" << received.completed
                  << " rejected=" << received.rejected << '\n';
    } else {
        std::cout << "publication failed\n";
    }
}

int main() {
    try {
        run_publication(true);
        run_publication(false);
    } catch (const std::system_error& error) {
        std::cerr << "thread operation failed: " << error.what() << '\n';
        return EXIT_FAILURE;
    }
}
