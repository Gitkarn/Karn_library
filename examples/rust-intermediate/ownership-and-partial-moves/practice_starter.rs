#[derive(Debug)]
struct Order {
    label: String,
    quantity: u32,
}

struct Ticket {
    label: String,
}

impl Drop for Ticket {
    fn drop(&mut self) {
        println!("closed {}", self.label);
    }
}

fn new_order() -> Order {
    let input = String::from(" 42 ");
    Order {
        label: String::from("sample"),
        quantity: input.trim().parse().expect("numeric quantity"),
    }
}

fn main() {
    let order = new_order();
    // 1. label을 이동하고 quantity를 복사해 양쪽에서 읽는다.
    println!("{}, {}", order.label, order.quantity);

    let order = new_order();
    // 2. label을 빌려 읽고, 독립적으로 편집할 String도 만든다.
    println!("{order:?}");

    let ticket = Ticket {
        label: String::from("pickup"),
    };
    // 3. Ticket이 정리된 뒤에도 쓸 수 있는 String을 만든다.
    println!("{}", ticket.label);
}
