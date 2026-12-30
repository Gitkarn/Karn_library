use std::num::ParseIntError;

#[derive(Debug)]
enum QuantityError {
    Parse(ParseIntError),
}

fn parse_quantity(input: &str) -> Result<u32, QuantityError> {
    let value = input.trim().parse::<u32>().map_err(QuantityError::Parse)?;
    Ok(value)
}

fn main() {
    assert_eq!(parse_quantity(" 42 ").unwrap(), 42);
    let QuantityError::Parse(cause) = parse_quantity("four").unwrap_err();
    assert_eq!(cause, "four".parse::<u32>().unwrap_err());
    println!("수량 42, 변환 원인 보존");
}
