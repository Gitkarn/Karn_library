#include <iostream>
#include <string>
#include <utility>

class Book {
public:
    Book(std::string title, int pages)
        : title_(std::move(title)), pages_(pages >= 1 ? pages : 1) {}

    void add_pages(int delta) {
        if (delta > 0) {
            pages_ += delta;
        }
    }

    const std::string& title() const { return title_; }
    int pages() const { return pages_; }

private:
    std::string title_;
    int pages_;
};

void show_book(const Book& b) {
    std::cout << b.title() << " (" << b.pages() << "p)\n";
}

int main() {
    Book b("Modern C++", 200);
    b.add_pages(50);
    b.add_pages(-10);
    show_book(b);

    Book invalid("Draft", 0);
    show_book(invalid);
    return 0;
}
