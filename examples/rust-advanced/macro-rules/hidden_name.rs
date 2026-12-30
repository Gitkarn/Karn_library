macro_rules! read_local {
    () => {
        value
    };
}

fn main() {
    let value = 10;
    println!("{}", read_local!());
}
