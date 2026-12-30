fn choose_label(left: &str, right: &str) -> &str {
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}

fn main() {
    println!("{}", choose_label("stock", "pickup"));
}
