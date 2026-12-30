use std::fmt::Display;

// --8<-- [start:inline]
fn print_larger<T: Ord + Display>(left: &T, right: &T) {
    let winner = if left >= right { left } else { right };
    println!("{winner}");
}
// --8<-- [end:inline]

// --8<-- [start:where]
fn print_labeled_larger<T, L>(label: &L, left: &T, right: &T)
where
    T: Ord + Display,
    L: Display,
{
    print!("{label}: ");
    print_larger(left, right);
}
// --8<-- [end:where]

fn main() {
    print_larger(&12, &7);
    print_labeled_larger(&"priority", &3, &12);
    print_labeled_larger(&2, &String::from("amber"), &String::from("birch"));
}
