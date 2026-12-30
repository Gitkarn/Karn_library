struct Pair<T>(T, T);

impl<T> Pair<T> {
    fn second(&self) -> &T {
        &self.1
    }
}

fn borrow<T>(value: &T) -> &T {
    value
}

fn main() {
    let labels = Pair(String::from("pickup"), String::from("stock"));
    let quantities = Pair(12_i32, 8);
    let second_label: &String = borrow(labels.second());
    let second_quantity: &i32 = borrow(quantities.second());

    assert_eq!(second_label, "stock");
    assert_eq!(*second_quantity, 8);
    assert_eq!(labels.0, "pickup");

    let queue: Vec<Pair<String>> = Vec::new();
    assert!(queue.is_empty());
    println!("quiz=ok");
}
