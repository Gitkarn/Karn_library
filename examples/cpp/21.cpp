#include <iostream>
#include <iterator>
#include <vector>

struct Alert {
    int id;
    bool delivered;
};

int main() {
    std::vector<Alert> alerts{
        {42, false},
        {17, true},
        {23, true},
        {51, false},
        {68, true},
    };

    {
        const auto first = std::next(alerts.cbegin());
        const auto last = std::next(first, 2);
        std::cout << "window (" << std::distance(first, last) << "):";
        for (auto it = first; it != last; ++it) {
            std::cout << ' ' << it->id;
        }
        std::cout << '\n';
    }

    const auto before = alerts.size();
    for (auto it = alerts.begin(); it != alerts.end();) {
        if (it->delivered) {
            it = alerts.erase(it);
        } else {
            ++it;
        }
    }

    std::cout << "removed: " << before - alerts.size() << '\n';
    std::cout << "pending:";
    for (const Alert& alert : alerts) {
        std::cout << ' ' << alert.id;
    }
    std::cout << '\n';
}
