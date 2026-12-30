fn choose_label<'a>(left: &'a str, right: &'a str) -> &'a str {
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}

fn clean_label(raw: &str) -> &str {
    raw.trim()
}

fn main() {
    let saved = String::from("  stock  ");
    let left = clean_label(&saved);
    {
        let typed = String::from("  pickup  ");
        let right = clean_label(&typed);
        let chosen = choose_label(left, right);
        println!("chosen={chosen}");
    }
    println!("saved={left}");
}
