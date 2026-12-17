fn first_even(numbers: &[i32]) -> Option<i32> {
    for n in numbers {
        if n % 2 == 0 {
            return Some(*n);
        }
    }
    None
}

fn main() {
    let found = first_even(&[1, 3, 5]);
    println!("{}", found.unwrap());
}
