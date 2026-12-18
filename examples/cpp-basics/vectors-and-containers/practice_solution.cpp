#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::vector<int> nums;
    nums.push_back(10);
    nums.push_back(20);
    nums.push_back(30);

    int sum = 0;
    for (int n : nums) {
        sum += n;
    }
    std::cout << "vector 크기: " << nums.size() << ", 합계: " << sum << "\n";

    std::array<int, 3> fixed = {3, 6, 9};
    std::cout << "array at(1): " << fixed.at(1) << "\n";

    std::map<std::string, int> versions = {{"cpp", 20}, {"rust", 1}};
    std::cout << "python 존재: " << (versions.contains("python") ? "예" : "아니오") << "\n";
    std::cout << "cpp 버전: " << versions.at("cpp") << "\n";
    std::cout << "map 크기: " << versions.size() << "\n";
    return 0;
}
