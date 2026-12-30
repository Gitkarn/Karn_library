struct Order {
    label: String,
}

struct Stock {
    count: u32,
}

fn main() {
    let order = Order {
        label: String::from("pickup"),
    };
    let stock = Stock { count: 8 };

    // 1단계에서 공통 메서드 호출로 바꿉니다.
    println!("order={}", order.label);
    println!("stock={}", stock.count);

    // 2단계에서 제네릭 함수를, 3단계에서 참조 배열을 사용합니다.
}
