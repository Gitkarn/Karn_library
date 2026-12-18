#include <iostream>
#include <vector>

int main() {
    std::vector<int> temps = {18, -5, 27, 32, -999, 25};
    int valid_count = 0;
    int hot_count = 0;

    for (const auto& t : temps) {
        if (t == -999) {
            break;
        }
        if (t < 0) {
            continue;
        }
        ++valid_count;
        if (t >= 25) {
            ++hot_count;
        }
    }

    int sum_idx = 0;
    for (int i = 1; i <= valid_count; ++i) {
        sum_idx += i;
    }

    std::cout << "유효 측정: " << valid_count << "건\n";
    std::cout << "더운 날(25도 이상): " << hot_count << "건\n";
    std::cout << "1~" << valid_count << " 합: " << sum_idx << "\n";
    return 0;
}
