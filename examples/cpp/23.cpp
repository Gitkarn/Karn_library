#include <algorithm>
#include <iostream>
#include <iterator>
#include <vector>

struct Task {
    char id;
    int priority;
};

auto make_below(int threshold) {
    return [threshold](const Task& task) { return task.priority < threshold; };
}

void print_match(const char* label, const std::vector<Task>& tasks,
                 std::vector<Task>::const_iterator match) {
    std::cout << label;
    if (match != tasks.cend()) {
        std::cout << match->id;
    } else {
        std::cout << "none";
    }
    std::cout << '\n';
}

int main() {
    std::vector<Task> tasks{{'A', 2}, {'B', 1}, {'C', 2}, {'D', 3}};
    std::stable_sort(tasks.begin(), tasks.end(), [](const Task& left, const Task& right) {
        return left.priority < right.priority;
    });
    std::cout << "sorted:";
    for (const Task& task : tasks) {
        std::cout << ' ' << task.id << '=' << task.priority;
    }
    std::cout << '\n';

    int target = 2;
    const auto snapshot = [target](const Task& task) { return task.priority == target; };
    const auto current = [&target](const Task& task) { return task.priority == target; };
    target = 4;
    print_match("snapshot: ", tasks, std::find_if(tasks.cbegin(), tasks.cend(), snapshot));
    print_match("current: ", tasks, std::find_if(tasks.cbegin(), tasks.cend(), current));

    const auto below_two = make_below(2);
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
