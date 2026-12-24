#include <stdio.h>
#include <string.h>

static void inspect(const char *label, const char bytes[], size_t capacity) {
    size_t i = 0;
    while (i < capacity && bytes[i] != '\0') {
        ++i;
    }

    if (i == capacity) {
        printf("%s: capacity=%zu no terminator\n", label, capacity);
        return;
    }
    printf("%s: capacity=%zu length=%zu text=\"%s\"\n",
           label, capacity, strlen(bytes), bytes);
}

int main(void) {
    const char word[] = "CPU";
    const char embedded[] = {'A', '\0', 'B', '\0'};
    const char raw[] = {'A', 'B', 'C'};
    const char empty[] = "";

    inspect("word", word, sizeof word);
    inspect("embedded", embedded, sizeof embedded);
    inspect("raw", raw, sizeof raw);
    inspect("empty", empty, sizeof empty);
    return 0;
}
