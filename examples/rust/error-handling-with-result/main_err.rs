use std::num::ParseIntError;

fn main() -> Result<(), ParseIntError> {
    let n: i32 = "12a".parse()?;
    println!("{n}");
    Ok(())
}
