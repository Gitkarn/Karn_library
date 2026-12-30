#[derive(Debug)]
struct Order {
    label: String,
    sku: String,
    quantity: u32,
}

fn main() {
    let order = Order {
        label: String::from("sample"),
        sku: String::from("A-17"),
        quantity: 42,
    };
    let Order {
        label,
        ref sku,
        quantity,
    } = order;

    println!("label={label}, sku={sku}, quantity={quantity}");
    let mut sku_copy = order.sku.clone();
    sku_copy.push_str("-copy");
    println!("original={}, copy={sku_copy}", order.sku);
    println!("remaining quantity={}", order.quantity);
}
