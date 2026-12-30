fn main() {
    let mut minutes = vec![3_u32, 5, 9];
    for value in minutes.iter_mut() {
        *value += 1;
    }
    println!("updated: {minutes:?}");

    let labels = vec![String::from("scan"), String::from("build")];
    for label in labels.iter() {
        println!("{label}");
    }
    println!("label count: {}", labels.len());

    let raw_minutes = vec![3_u32, 5, 9];
    let pipeline = || raw_minutes.iter().map(|value| value + 1);
    let total: u32 = pipeline().sum();
    println!("total: {total}");
    println!("count: {}", pipeline().count());
}
