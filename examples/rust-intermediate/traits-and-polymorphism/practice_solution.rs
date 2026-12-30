struct Order {
    label: String,
}

struct Stock {
    count: u32,
}

// --8<-- [start:implementations]
trait Output {
    fn line(&self) -> String;
}

impl Output for Order {
    fn line(&self) -> String {
        format!("order={}", self.label)
    }
}

impl Output for Stock {
    fn line(&self) -> String {
        format!("stock={}", self.count)
    }
}
// --8<-- [end:implementations]

// --8<-- [start:static]
fn show<T: Output>(item: &T) {
    println!("one: {}", item.line());
}
// --8<-- [end:static]

fn main() {
    let order = Order {
        label: String::from("pickup"),
    };
    let stock = Stock { count: 8 };

    show(&order);
    show(&stock);

    // --8<-- [start:dynamic]
    let items: [&dyn Output; 2] = [&stock, &order];
    for item in items {
        println!("queue: {}", item.line());
    }
    println!("still owned: {}", order.label);
    // --8<-- [end:dynamic]
}
