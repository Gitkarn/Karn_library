fn sign(n: i32) -> &'static str {
    match n {
        x if x > 0 => "positive",
        x if x <= 0 => "not positive",
    }
}

fn main() {
    println!("{}", sign(3));
}
