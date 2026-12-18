#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>

// TODO: std::vector<int>에 10, 20, 30을 push_back으로 추가하고 크기와 합계를 출력하세요.
// TODO: std::array<int, 3>으로 {3, 6, 9}를 만들고 at(1) 값을 출력하세요.
// TODO: std::map<std::string, int>에 {"cpp": 20, "rust": 1}을 넣고,
//       contains("python")으로 존재 여부를 확인한 뒤 "cpp" 값을 at()으로 출력하세요.

int main() {
    std::vector<int> nums;
    std::array<int, 3> fixed = {3, 6, 9};
    std::map<std::string, int> versions = {{"cpp", 20}, {"rust", 1}};
    (void)nums;
    (void)fixed;
    (void)versions;
    std::cout << "준비 완료\n";
    return 0;
}
