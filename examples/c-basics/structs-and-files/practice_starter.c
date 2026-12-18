#include <stdio.h>

/* TODO 1: char title[32]와 int pages를 멤버로 갖는 Book 구조체를 typedef로 정의하세요. */

/* TODO 2: Book 포인터를 받아 pages가 0보다 크면 파일에 "제목 (쪽수p)\n" 형식으로 기록하는
 * save_book(const char *path, const Book *b) 함수를 작성하세요.
 * 성공 시 0, 실패 시 -1을 반환합니다.
 */

int main(void) {
    const char *path = "/tmp/c_basics_06_practice.txt";
    (void)path;

    /* TODO 3: title="C Basics", pages=180인 Book을 만들고 save_book으로 저장한 뒤,
     * 파일을 다시 열어 첫 줄을 읽어 출력하고 remove(path)로 정리하세요.
     * 목표 출력: C Basics (180p)
     */
    return 0;
}
