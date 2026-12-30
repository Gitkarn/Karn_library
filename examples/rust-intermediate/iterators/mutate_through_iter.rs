fn main() {
    let minutes = vec![3_u32, 5, 9];
    for value in minutes.iter() {
        *value += 1;
    }
    println!("{minutes:?}");
}
