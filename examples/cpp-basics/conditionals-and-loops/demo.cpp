#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {95, 72, -1, 84, 58, 999, 100};
    int pass_count = 0;
    int sum = 0;

    for (const auto& score : scores) {
        if (score == 999) {
            std::cout << "종료 신호(999) 발견: 반복 중단\n";
            break;
        }
        if (score < 0 || score > 100) {
            std::cout << "잘못된 점수 건너뜀: " << score << "\n";
            continue;
        }

        char grade = 'F';
        switch (score / 10) {
            case 10:
                [[fallthrough]];
            case 9:
                grade = 'A';
                break;
            case 8:
                grade = 'B';
                break;
            case 7:
                grade = 'C';
                break;
            default:
                grade = 'F';
                break;
        }

        if (score >= 60) {
            ++pass_count;
        }
        sum += score;
        std::cout << "점수 " << score << " -> 등급 " << grade << "\n";
    }

    int countdown = 3;
    std::cout << "카운트다운:";
    while (countdown > 0) {
        std::cout << ' ' << countdown;
        --countdown;
    }
    std::cout << "\n유효 합계: " << sum << ", 합격 수: " << pass_count << "\n";
    return 0;
}
