struct Order;
struct Stock;

fn main() {
    let order = Order;
    let stock = Stock;
    let _items = [&order, &stock];
}
