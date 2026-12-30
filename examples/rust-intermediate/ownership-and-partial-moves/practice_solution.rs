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
    // --8<-- [start:move]
    let order = new_order();
    let quantity = order.quantity;
    let label = order.label;
    println!("moved={label}, copied={quantity}, remaining={}", order.quantity);
    // --8<-- [end:move]

    // --8<-- [start:borrow_clone]
    let order = new_order();
    let label = order.label.as_str();
    println!("borrowed={label}, order={order:?}");
    let mut edited = order.label.clone();
    edited.push_str("-copy");
    println!("original={}, edited={edited}, quantity={}", order.label, order.quantity);
    // --8<-- [end:borrow_clone]

    // --8<-- [start:drop]
    let saved;
    {
        let ticket = Ticket {
            label: String::from("pickup"),
        };
        saved = ticket.label.clone();
    }
    println!("saved={saved}");
    // --8<-- [end:drop]
}
