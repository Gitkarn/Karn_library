#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> prices{1200, 4500, 3000, 1800, 5000};
    int limit = 3000;

    std::sort(prices.begin(), prices.end(),
              [](int a, int b) { return a > b; });

    auto over_limit = std::count_if(prices.begin(), prices.end(),
                                    [limit](int p) { return p >= limit; });

    auto it = std::find(prices.begin(), prices.end(), 1800);

    std::cout << "top: " << prices.front() << '\n';
    std::cout << "over_limit: " << over_limit << '\n';
    std::cout << "has_1800: " << (it != prices.end() ? "yes" : "no") << '\n';
    return 0;
}
