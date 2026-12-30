use std::fmt::Display;

fn labeled_larger<T, L>(label: &L, left: &T, right: &T) -> String
where
    T: Ord + Display,
    L: Display,
{
    let winner = if left >= right { left } else { right };
    format!("{label}: {winner}")
}

fn main() {
    assert_eq!(labeled_larger(&"equal", &4, &4), "equal: 4");
    assert_eq!(labeled_larger(&3, &1, &2), "3: 2");
    let first = String::from("lake");
    let second = String::from("hill");
    assert_eq!(labeled_larger(&"place", &first, &second), "place: lake");
    assert_eq!(first, "lake");
    println!("quiz=ok");
}
