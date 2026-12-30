fn main() {
    let labels = vec![String::from("scan"), String::from("build")];
    for label in labels.into_iter() {
        println!("{label}");
    }
    println!("remaining: {}", labels.len());
}
