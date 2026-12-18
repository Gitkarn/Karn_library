#include <algorithm>
#include <iostream>
#include <vector>

void print_vec(const char* label, const std::vector<int>& v) {
    std::cout << label << ":";
    for (int x : v) {
        std::cout << ' ' << x;
    }
    std::cout << '\n';
}

int main() {
    std::vector<int> scores{72, 95, 60, 88, 95};

    std::sort(scores.begin(), scores.end());
    print_vec("asc", scores);

    std::sort(scores.begin(), scores.end(),
              [](int a, int b) { return a > b; });
    print_vec("desc", scores);

    auto it = std::find(scores.begin(), scores.end(), 88);
    if (it != scores.end()) {
        std::cout << "found: " << *it << '\n';
    }

    int cutoff = 80;
    auto passed = std::count_if(scores.begin(), scores.end(),
                                [cutoff](int s) { return s >= cutoff; });
    std::cout << "passed: " << passed << '\n';

    int total = 0;
    std::for_each(scores.begin(), scores.end(),
                  [&total](int s) { total += s; });
    std::cout << "total: " << total << '\n';
    return 0;
}
