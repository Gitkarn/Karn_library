#include <iostream>
#include <memory>
#include <utility>

class Notification {
public:
    explicit Notification(int id) : id_{id} {}

    virtual ~Notification() {
        std::cout << "- Notification " << id_ << '\n';
    }

    int id() const { return id_; }
    virtual const char* kind() const = 0;

private:
    int id_;
};

class UrgentNotification : public Notification {
public:
    explicit UrgentNotification(int id) : Notification{id} {}

    ~UrgentNotification() override {
        std::cout << "- UrgentNotification\n";
    }

    const char* kind() const override { return "urgent"; }
};

class RoutineNotification : public Notification {
public:
    explicit RoutineNotification(int id) : Notification{id} {}

    ~RoutineNotification() override {
        std::cout << "- RoutineNotification\n";
    }

    const char* kind() const override { return "routine"; }
};

void deliver(const Notification& notice) {
    std::cout << "deliver " << notice.id() << ' ' << notice.kind() << '\n';
}

int main() {
    RoutineNotification routine{8};
    deliver(routine);

    {
        auto urgent = std::make_unique<UrgentNotification>(7);
        std::unique_ptr<Notification> owner = std::move(urgent);
        std::cout << std::boolalpha << "source empty: " << (urgent == nullptr) << '\n';
        deliver(*owner);
        std::cout << "leave owner scope\n";
    }

    std::cout << "leave main\n";
}
