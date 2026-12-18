#include <stdio.h>

typedef struct {
    char name[32];
    int score;
} Student;

static void add_bonus(Student *s, int bonus) {
    if (s == NULL) {
        return;
    }
    s->score += bonus;
}

int main(void) {
    /* 1. 구조체 초기화와 멤버 접근 (. 과 ->) */
    Student s1 = {.name = "Minji", .score = 88};
    Student s2 = {.name = "Jinho", .score = 92};
    add_bonus(&s1, 5);
    printf("%s: %d\n", s1.name, s1.score);

    /* 2. 임시 파일에 쓰기 (fopen, fprintf, fclose) */
    const char *path = "/tmp/c_basics_06_demo.txt";
    FILE *out = fopen(path, "w");
    if (out == NULL) {
        perror("fopen(w) failed");
        return 1;
    }
    fprintf(out, "%s %d\n", s1.name, s1.score);
    fprintf(out, "%s %d\n", s2.name, s2.score);
    if (fclose(out) != 0) {
        perror("fclose(out) failed");
        remove(path);
        return 1;
    }

    /* 3. 파일에서 한 줄씩 읽기 (fopen, fgets, fclose) */
    FILE *in = fopen(path, "r");
    if (in == NULL) {
        perror("fopen(r) failed");
        remove(path);
        return 1;
    }
    char line[64];
    int line_no = 1;
    while (fgets(line, (int)sizeof(line), in) != NULL) {
        printf("[%d] %s", line_no, line);
        line_no++;
    }
    if (ferror(in)) {
        perror("fgets failed");
    }
    fclose(in);

    /* 4. 임시 파일 정리 */
    remove(path);
    return 0;
}
