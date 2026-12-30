use std::num::ParseIntError;

pub fn parse_quantity(input: &str) -> Result<u32, ParseIntError> {
    input.trim().parse::<u32>()
}

#[cfg(test)]
mod tests {
    use super::parse_quantity;

    #[test]
    fn parses_quantity_with_spaces() {
        let input = String::from(" 42 ");
        assert_eq!(parse_quantity(&input), Ok(42));
        assert_eq!(input, " 42 ");
    }

    #[test]
    fn rejects_non_numeric_input() {
        assert!(parse_quantity("four").is_err());
    }
}
