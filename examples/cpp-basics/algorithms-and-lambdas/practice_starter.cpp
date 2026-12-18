#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> prices{1200, 4500, 3000, 1800, 5000};
    int limit = 3000;

    // TODO 1: std::sort와 람다로 prices를 내림차순 정렬하세요.
    // TODO 2: std::count_if와 [limit] 캡처로 limit 이상인 개수를 구하세요.
    // TODO 3: std::find로 1800이 있는지 찾아 결과를 출력하세요.
    std::cout << "count: " << prices.size() << ", limit: " << limit << '\n';
    return 0;
}
