use std::{error::Error, fmt, num::ParseIntError};

// --8<-- [start:errors]
#[derive(Debug)]
enum QuantityError {
    Parse(ParseIntError),
    Zero,
    AboveLimit { value: u32, max: u32 },
}

impl fmt::Display for QuantityError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Parse(_) => write!(f, "수량 변환 실패"),
            Self::Zero => write!(f, "수량은 1 이상이어야 합니다."),
            Self::AboveLimit { value, max } => write!(f, "수량 {value} (상한 {max} 초과)"),
        }
    }
}

impl Error for QuantityError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Parse(cause) => Some(cause),
            Self::Zero | Self::AboveLimit { .. } => None,
        }
    }
}
// --8<-- [end:errors]

// --8<-- [start:parse]
impl From<ParseIntError> for QuantityError {
    fn from(cause: ParseIntError) -> Self {
        Self::Parse(cause)
    }
}

fn parse_quantity(input: &str, max: u32) -> Result<u32, QuantityError> {
    let value = input.trim().parse::<u32>()?;
    match value {
        0 => Err(QuantityError::Zero),
        value if value > max => Err(QuantityError::AboveLimit { value, max }),
        value => Ok(value),
    }
}
// --8<-- [end:parse]

// --8<-- [start:cases]
fn main() {
    for (input, expected) in [(" 3 ", 3), ("1", 1), ("5", 5)] {
        assert_eq!(parse_quantity(input, 5).unwrap(), expected);
    }

    let parse = parse_quantity("many", 5).unwrap_err();
    assert!(matches!(parse, QuantityError::Parse(_)));
    assert!(parse.source().is_some());
    assert_eq!(parse.to_string(), "수량 변환 실패");

    let zero = parse_quantity("0", 5).unwrap_err();
    assert!(matches!(zero, QuantityError::Zero));
    assert!(zero.source().is_none());
    assert_eq!(zero.to_string(), "수량은 1 이상이어야 합니다.");

    let above = parse_quantity("6", 5).unwrap_err();
    assert!(matches!(
        above,
        QuantityError::AboveLimit { value: 6, max: 5 }
    ));
    assert!(above.source().is_none());
    assert_eq!(above.to_string(), "수량 6 (상한 5 초과)");

    println!("{parse}");
    println!("{zero}");
    println!("{above}");
}
// --8<-- [end:cases]
