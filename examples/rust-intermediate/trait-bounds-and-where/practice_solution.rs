use std::fmt::Display;

// --8<-- [start:smaller]
fn print_smaller<T: Ord + Display>(left: &T, right: &T) {
    let winner = if left <= right { left } else { right };
    println!("{winner}");
}
// --8<-- [end:smaller]

// --8<-- [start:labeled]
fn print_labeled_smaller<T, L>(label: &L, left: &T, right: &T)
where
    T: Ord + Display,
    L: Display,
{
    print!("{label}: ");
    print_smaller(left, right);
}
// --8<-- [end:labeled]

fn main() {
    print_smaller(&9, &4);
    print_labeled_smaller(&"minimum", &9, &4);

    // --8<-- [start:borrow]
    let first = String::from("amber");
    let second = String::from("birch");
    print_labeled_smaller(&2, &first, &second);
    println!("original: {first}, {second}");
    // --8<-- [end:borrow]
}
