// --8<-- [start:trait]
trait Output {
    fn line(&self) -> String;
}
// --8<-- [end:trait]

struct Order {
    label: String,
}

struct Stock {
    count: u32,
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

fn print_one<T: Output>(item: &T) {
    println!("{}", item.line());
}

fn main() {
    let order = Order {
        label: String::from("pickup"),
    };
    let stock = Stock { count: 8 };

    println!("static");
    print_one(&order);
    print_one(&stock);

    println!("dynamic");
    let items: [&dyn Output; 2] = [&order, &stock];
    for item in items {
        println!("{}", item.line());
    }
}
