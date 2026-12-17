use std::collections::HashMap;

fn main() {
    let mut owners = HashMap::new();
    let key = String::from("apple");
    owners.insert(key, 1);
    println!("{} {}", key, owners.len());
}
