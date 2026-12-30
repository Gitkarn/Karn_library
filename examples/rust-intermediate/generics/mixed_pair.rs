fn pair<T>(first: T, second: T) -> (T, T) {
    (first, second)
}

fn main() {
    let _mixed = pair(12_i32, String::from("pickup"));
}
