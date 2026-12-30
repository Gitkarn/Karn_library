use std::{error::Error, fmt, num::ParseIntError};

// --8<-- [start:enum]
#[derive(Debug)]
enum QuantityError {
    Parse(ParseIntError),
    OutOfRange { value: u32 },
}
// --8<-- [end:enum]

// --8<-- [start:traits]
impl fmt::Display for QuantityError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Parse(_) => write!(f, "수량은 u32로 변환할 수 있어야 합니다."),
            Self::OutOfRange { value } => write!(f, "수량 {value} (허용 범위 1~100)"),
        }
    }
}

impl Error for QuantityError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Parse(cause) => Some(cause),
            Self::OutOfRange { .. } => None,
        }
    }
}
// --8<-- [end:traits]

// --8<-- [start:parse]
impl From<ParseIntError> for QuantityError {
    fn from(cause: ParseIntError) -> Self {
        Self::Parse(cause)
    }
}

fn parse_quantity(input: &str) -> Result<u32, QuantityError> {
    let value = input.trim().parse::<u32>()?;
    if !(1..=100).contains(&value) {
        return Err(QuantityError::OutOfRange { value });
    }
    Ok(value)
}
// --8<-- [end:parse]

fn main() {
    for input in [" 42 ", "1", "100", "four", "0", "101"] {
        match parse_quantity(input) {
            Ok(value) => println!("{input:?} → {value}"),
            Err(error) => println!(
                "{input:?} → {error} (원인 있음: {})",
                error.source().is_some()
            ),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_normal_values_and_both_limits() {
        for (input, expected) in [(" 42 ", 42), ("1", 1), ("100", 100)] {
            assert_eq!(parse_quantity(input).unwrap(), expected);
        }
    }

    #[test]
    fn parse_failure_keeps_its_cause_and_display() {
        for input in ["four", " ", "-1", "4294967296"] {
            let expected = input.trim().parse::<u32>().unwrap_err();
            let error = parse_quantity(input).unwrap_err();
            assert!(matches!(error, QuantityError::Parse(_)));
            assert_eq!(error.to_string(), "수량은 u32로 변환할 수 있어야 합니다.");
            let cause = error.source().unwrap().downcast_ref::<ParseIntError>();
            assert_eq!(cause, Some(&expected));
        }
    }

    #[test]
    fn validation_failure_keeps_value_without_cause() {
        for (input, value) in [("0", 0), ("101", 101), ("4294967295", u32::MAX)] {
            let error = parse_quantity(input).unwrap_err();
            assert!(
                matches!(error, QuantityError::OutOfRange { value: actual } if actual == value)
            );
            assert_eq!(error.to_string(), format!("수량 {value} (허용 범위 1~100)"));
            assert!(error.source().is_none());
        }
    }
}
