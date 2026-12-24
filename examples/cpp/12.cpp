#include <cstdio>
#include <memory>
#include <stdexcept>

struct FileCloser {
    void operator()(std::FILE* file) const noexcept {
        if (std::fclose(file) == EOF) {
            std::fputs("close failed\n", stderr);
            return;
        }
        std::puts("close file");
    }
};

class Session {
    // Pair the FILE* with its cleanup function.
    std::unique_ptr<std::FILE, FileCloser> file_;

public:
    explicit Session(bool fail_acquire)
        : file_{fail_acquire ? nullptr : std::tmpfile()} {
        if (!file_) {
            throw std::runtime_error{"open failed"};
        }
        std::puts("open file");
    }

    void write() {
        if (std::fputs("hello\n", file_.get()) == EOF) {
            throw std::runtime_error{"write failed"};
        }
        std::puts("write done");
    }
};

enum class Path { normal, early_return, exception, acquire_failure };

void run(Path path) {
    Session session{path == Path::acquire_failure};
    if (path == Path::early_return) {
        std::puts("return early");
        return;
    }
    if (path == Path::exception) {
        std::puts("throw");
        throw std::runtime_error{"work failed"};
    }
    session.write();
}

void demonstrate(const char* heading, Path path) {
    std::puts(heading);
    try {
        run(path);
    } catch (const std::runtime_error& error) {
        std::printf("caught: %s\n", error.what());
    }
}

int main() {
    demonstrate("[normal]", Path::normal);
    demonstrate("[early return]", Path::early_return);
    demonstrate("[exception]", Path::exception);
    demonstrate("[acquire failure]", Path::acquire_failure);
}
