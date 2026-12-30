use std::fmt::Display;

#[derive(PartialEq, Eq, PartialOrd, Ord)]
struct Score(u32);

fn print_larger<T: Ord + Display>(left: &T, right: &T) {
    let winner = if left >= right { left } else { right };
    println!("{winner}");
}

fn main() {
    print_larger(&Score(12), &Score(7));
}
