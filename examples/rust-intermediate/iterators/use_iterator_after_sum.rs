fn main() {
    let minutes = vec![3_u32, 5, 9];
    let pipeline = minutes.iter().map(|value| value + 1);

    let total: u32 = pipeline.sum();
    println!("total: {total}");
    println!("count: {}", pipeline.count());
}
