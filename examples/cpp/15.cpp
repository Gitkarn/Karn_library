#include <iostream>
#include <memory>
#include <string_view>
#include <type_traits>
#include <utility>

struct Document {
    std::string_view title;

    explicit Document(std::string_view name) : title{name} {}

    ~Document() {
        std::cout << "destroy document: " << title << '\n';
    }
};

using Draft = std::unique_ptr<Document>;
using Published = std::shared_ptr<Document>;

static_assert(!std::is_copy_constructible_v<Draft>);
static_assert(std::is_constructible_v<Published, Draft&&>);
static_assert(!std::is_constructible_v<Draft, Published&&>);

void preview(const Document& document) {
    std::cout << "preview: " << document.title << '\n';
}

Published publish(Draft draft) {
    return Published{std::move(draft)};
}

void document_ownership() {
    auto draft = std::make_unique<Document>("guide");
    preview(*draft);

    auto catalog = publish(std::move(draft));
    std::cout << "draft empty: " << std::boolalpha << (draft == nullptr) << '\n';

    auto reader = catalog;
    std::weak_ptr<Document> bookmark = catalog;
    std::cout << "document owners: " << catalog.use_count() << '\n';

    catalog.reset();
    if (auto open = bookmark.lock()) {
        reader.reset();
        std::cout << "open from bookmark: " << open->title << '\n';
    }

    if (auto open = bookmark.lock()) {
        std::cout << "open from bookmark: " << open->title << '\n';
    } else {
        std::cout << "bookmark expired\n";
    }
}

struct Folder {
    std::string_view name;
    int& destroyed;
    std::shared_ptr<Folder> child;
    std::weak_ptr<Folder> parent;

    Folder(std::string_view name, int& destroyed)
        : name{name}, destroyed{destroyed} {}

    ~Folder() {
        ++destroyed;
        std::cout << "destroy folder: " << name << '\n';
    }
};

void folder_ownership() {
    int destroyed = 0;
    auto root = std::make_shared<Folder>("root", destroyed);
    auto child = std::make_shared<Folder>("notes", destroyed);
    root->child = child;
    child->parent = root;

    if (auto parent = child->parent.lock()) {
        std::cout << "parent of " << child->name << ": " << parent->name << '\n';
    }

    root.reset();
    if (!child->parent.lock()) {
        std::cout << "parent expired for: " << child->name << '\n';
    }
    child.reset();
    std::cout << "folders destroyed: " << destroyed << '\n';
}

int main() {
    document_ownership();
    folder_ownership();
}
