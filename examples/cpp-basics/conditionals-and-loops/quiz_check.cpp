#include <cassert>
#include <iostream>
#include <vector>

int main() {
    // Q2: switch에서 break를 생략하면 fall-through가 일어난다.
    int x = 1;
    int out = 0;
    switch (x) {
        case 1:
            out += 10;
            [[fallthrough]];
        case 2:
            out += 20;
            break;
        default:
            out += 100;
            break;
    }
    assert(out == 30);

    // Q3: 범위 기반 for에서 값 복사(auto v)는 원본을 바꾸지 않고, auto&는 원본을 바꾼다.
    std::vector<int> nums = {1, 2, 3};
    for (auto v : nums) {
        v *= 10;
        (void)v;
    }
    assert(nums[0] == 1 && nums[1] == 2 && nums[2] == 3);

    for (auto& v : nums) {
        v *= 10;
    }
    assert(nums[0] == 10 && nums[1] == 20 && nums[2] == 30);

    // Q4: continue는 현재 반복만 건너뛰고, break는 가장 안쪽 반복문을 즉시 종료한다.
    int total = 0;
    for (int i = 1; i <= 5; ++i) {
        if (i == 2) {
            continue;
        }
        if (i == 4) {
            break;
        }
        total += i;
    }
    assert(total == 4); // 1 + 3

    std::cout << "ok\n";
    return 0;
}
