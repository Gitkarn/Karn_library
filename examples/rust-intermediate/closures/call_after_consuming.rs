fn main() {
    let label = String::from("scan");
    let take_label = move || label;

    println!("{}", take_label());
    println!("{}", take_label());
}
