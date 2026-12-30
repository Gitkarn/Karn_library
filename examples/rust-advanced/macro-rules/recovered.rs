macro_rules! read_local {
    ($value:ident) => {
        $value
    };
}

fn main() {
    let value = 10;
    println!("explicit input: {}", read_local!(value));
}
