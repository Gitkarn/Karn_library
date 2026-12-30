use std::num::ParseIntError;

enum QuantityError {
    Parse(ParseIntError),
}

fn parse_quantity(input: &str) -> Result<u32, QuantityError> {
    let value = input.trim().parse::<u32>()?;
    Ok(value)
}

fn main() {
    let _ = parse_quantity("four");
}
