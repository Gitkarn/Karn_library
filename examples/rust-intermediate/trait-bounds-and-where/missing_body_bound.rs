fn print_larger<T: Ord>(left: &T, right: &T) {
    let winner = if left >= right { left } else { right };
    println!("{winner}");
}

fn main() {
    print_larger(&12, &7);
}
