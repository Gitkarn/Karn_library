#[derive(Debug)]
struct Order {
    label: String,
    quantity: u32,
}

fn main() {
    let order = Order {
        label: String::from("sample"),
        quantity: 42,
    };
    let quantity = order.quantity; // u32
    let label = order.label;       // String
    println!("{label}, {quantity}");
    println!("{}", order.quantity);
    println!("{order:?}");
}
