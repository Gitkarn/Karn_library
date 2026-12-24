#include <iostream>
#include <string>
#include <utility>

// struct는 기본 접근 제어가 public이다.
struct Point {
    int x = 0;
    int y = 0;
};

// class는 기본 접근 제어가 private이다.
class BankAccount {
public:
    BankAccount(std::string owner, int initial_balance)
        : owner_(std::move(owner)), balance_(initial_balance >= 0 ? initial_balance : 0) {}

    void deposit(int amount) {
        if (amount > 0) {
            balance_ += amount;
        }
    }

    bool withdraw(int amount) {
        if (amount <= 0 || amount > balance_) {
            return false;
        }
        balance_ -= amount;
        return true;
    }

    const std::string& owner() const { return owner_; }
    int balance() const { return balance_; }

private:
    std::string owner_;
    int balance_;
};

void print_summary(const BankAccount& acc) {
    // const 참조에서는 const 멤버 함수만 호출할 수 있다.
    std::cout << acc.owner() << " 잔액: " << acc.balance() << "\n";
}

int main() {
    Point p{3, 4};
    std::cout << "Point: (" << p.x << ", " << p.y << ")\n";

    BankAccount acc("Mina", 1000);
    acc.deposit(500);
    bool ok = acc.withdraw(2000);
    std::cout << "2000원 출금 성공: " << (ok ? "예" : "아니오") << "\n";
    acc.withdraw(300);
    print_summary(acc);
    return 0;
}
