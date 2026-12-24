#include <algorithm>
#include <iostream>
#include <iterator>
#include <vector>

struct Task {
    char id;
    int priority;
};

bool by_priority(const Task& left, const Task& right) {
    return left.priority < right.priority;
}

bool priority_two(const Task& task) {
    return task.priority == 2;
}

bool priority_four(const Task& task) {
    return task.priority == 4;
}

bool below_two(const Task& task) {
    return task.priority < 2;
}

int main() {
    std::vector<Task> tasks{{'A', 2}, {'B', 1}, {'C', 2}, {'D', 3}};
    std::stable_sort(tasks.begin(), tasks.end(), by_priority);
    std::cout << "sorted:";
    for (const Task& task : tasks) {
        std::cout << ' ' << task.id << '=' << task.priority;
    }
    std::cout << '\n';

    const auto found = std::find_if(tasks.cbegin(), tasks.cend(), priority_two);
    if (found != tasks.cend()) {
        std::cout << "first priority 2: " << found->id << '\n';
    }
    const auto missing = std::find_if(tasks.cbegin(), tasks.cend(), priority_four);
    std::cout << std::boolalpha << "priority 4 reaches end: "
              << (missing == tasks.cend()) << '\n';

    const auto kept_end = std::remove_if(tasks.begin(), tasks.end(), below_two);
    std::cout << "after remove_if: size=" << tasks.size()
              << " kept=" << std::distance(tasks.begin(), kept_end) << '\n';
    tasks.erase(kept_end, tasks.end());
    std::cout << "after erase: size=" << tasks.size() << " ids:";
    for (const Task& task : tasks) {
        std::cout << ' ' << task.id;
    }
    std::cout << '\n';
}
