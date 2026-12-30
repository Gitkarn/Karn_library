fn choose_label<'a>(left: &'a str, right: &'a str) -> &'a str {
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}

fn main() {
    let saved = String::from("stock");
    let chosen;
    {
        let typed = String::from("A");
        chosen = choose_label(&saved, &typed);
    }
    println!("{chosen}");
}
