fn pair<T, U>(first: T, second: U) -> (T, U) {
    (first, second)
}

fn main() {
    let (quantity, label) = pair(12_i32, String::from("pickup"));
    let empty: Vec<String> = Vec::new();
    println!("{quantity}: {label}, empty={}", empty.is_empty());
}
