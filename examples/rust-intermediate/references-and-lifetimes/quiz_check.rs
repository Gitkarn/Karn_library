fn choose_label<'a>(left: &'a str, right: &'a str) -> &'a str {
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}

fn saved_label<'a>(saved: &'a str, _typed: &str) -> &'a str {
    saved.trim()
}

fn main() {
    assert_eq!(choose_label("stock", "pickup"), "pickup");
    assert_eq!(choose_label("stock", "A"), "stock");
    assert_eq!(choose_label("AX", "BY"), "AX");

    let saved = String::from("  stock  ");
    let label;
    {
        let typed = String::from("A");
        label = saved_label(&saved, &typed);
    }
    assert_eq!(label, "stock");
    println!("quiz ok");
}
