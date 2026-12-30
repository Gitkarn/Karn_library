struct Pair<T> {
    first: T,
    second: T,
}

impl<T> Pair<T> {
    fn new(first: T, second: T) -> Self {
        Self { first, second }
    }

    fn first(&self) -> &T {
        &self.first
    }
}

// --8<-- [start:function]
fn borrow<T>(value: &T) -> &T {
    value
}
// --8<-- [end:function]

fn main() {
    let quantities = Pair::new(12_i32, 8);
    let labels = Pair::new(String::from("pickup"), String::from("stock"));

    println!("quantity={}", borrow(quantities.first()));
    println!("label={}", borrow(labels.first()));
    println!("second={} / {}", quantities.second, labels.second);
}
