#[derive(Clone, Copy)]
struct Quantity(u32);

struct Order {
    label: String,
    quantity: Quantity,
}

fn main() {
    let order = Order {
        label: String::from("sample"),
        quantity: Quantity(42),
    };
    let copied = order.quantity;
    let mut edited = order.label.clone();
    edited.push('!');
    assert_eq!(order.label, "sample");
    assert_eq!(edited, "sample!");

    let label = order.label;
    assert_eq!(label, "sample");
    assert_eq!(order.quantity.0, copied.0);
    assert_eq!(copied.0, 42);
    println!("quiz ok");
}
