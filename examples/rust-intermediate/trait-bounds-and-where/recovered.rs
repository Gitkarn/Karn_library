use std::fmt::{self, Display};

#[derive(PartialEq, Eq, PartialOrd, Ord)]
struct Score(u32);

impl Display for Score {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{} points", self.0)
    }
}

fn print_larger<T>(left: &T, right: &T)
where
    T: Ord + Display,
{
    let winner = if left >= right { left } else { right };
    println!("{winner}");
}

fn main() {
    print_larger(&12, &7);
    print_larger(&Score(12), &Score(7));
}
