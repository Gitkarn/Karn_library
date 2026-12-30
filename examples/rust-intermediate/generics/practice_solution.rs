struct Pair<T> {
    first: T,
    second: T,
}

impl<T> Pair<T> {
    fn new(first: T, second: T) -> Self {
        Self { first, second }
    }

    // --8<-- [start:first]
    fn first(&self) -> &T {
        &self.first
    }
    // --8<-- [end:first]

    // --8<-- [start:both]
    fn both(&self) -> (&T, &T) {
        (&self.first, &self.second)
    }
    // --8<-- [end:both]
}

fn main() {
    let quantities = Pair::new(12_i32, 8);
    let labels = Pair::new(String::from("pickup"), String::from("stock"));

    println!("number={}", quantities.first());
    println!("label={}", labels.first());

    let (_, other_quantity) = quantities.both();
    let (_, other_label) = labels.both();
    println!("other={other_quantity} / {other_label}");

    // --8<-- [start:queue]
    let mut queue = Vec::<Pair<String>>::new();
    queue.push(labels);
    println!("queued={}", queue[0].first());
    // --8<-- [end:queue]
}
