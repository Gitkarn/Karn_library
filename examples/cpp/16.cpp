#include <iostream>

class DeliveryStep {
public:
    explicit DeliveryStep(const char* name) : name_{name} {
        std::cout << "+ " << name_ << '\n';
    }

    ~DeliveryStep() {
        std::cout << "- " << name_ << '\n';
    }

private:
    const char* name_;
};

class Notification {
public:
    explicit Notification(int id) : id_{id} {
        std::cout << "+ Notification " << id_ << '\n';
    }

    Notification(const Notification& other) : id_{other.id_} {
        std::cout << "copy Notification " << id_ << '\n';
    }

    virtual ~Notification() {
        std::cout << "- Notification " << id_ << '\n';
    }

    int id() const { return id_; }
    virtual const char* kind() const { return "normal"; }

private:
    int id_;
};

class UrgentNotification : public Notification {
public:
    explicit UrgentNotification(int id)
        : Notification{id}, header_{"header"}, body_{"body"} {
        std::cout << "+ UrgentNotification\n";
    }

    ~UrgentNotification() override {
        std::cout << "- UrgentNotification\n";
    }

    const char* kind() const override { return "urgent"; }

private:
    DeliveryStep header_;
    DeliveryStep body_;
};

void show_by_value(Notification notice) {
    std::cout << "value: " << notice.id() << ' ' << notice.kind() << '\n';
}

void show_by_reference(const Notification& notice) {
    std::cout << "reference: " << notice.id() << ' ' << notice.kind() << '\n';
}

int main() {
    UrgentNotification urgent{7};
    show_by_value(urgent);
    show_by_reference(urgent);
    std::cout << "leave main\n";
}
