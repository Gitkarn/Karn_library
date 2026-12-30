// --8<-- [start:api]
use std::num::ParseIntError;

#[derive(Debug, PartialEq, Eq)]
pub enum ScoreError {
    InvalidNumber(ParseIntError),
    OutOfRange(u16),
}

// --8<-- [start:doctest]
/// Parses a score from 0 through 100, ignoring surrounding whitespace.
///
/// # Errors
///
/// Returns `ScoreError::InvalidNumber` when the trimmed text cannot be
/// parsed as a `u16`, or `ScoreError::OutOfRange` when the score exceeds 100.
///
/// # Examples
///
/// ```
/// use lesson_scores::parse_score;
///
/// assert_eq!(parse_score(" 42 "), Ok(42));
/// ```
///
/// ```
/// use lesson_scores::{ScoreError, parse_score};
///
/// assert_eq!(parse_score("101"), Err(ScoreError::OutOfRange(101)));
/// ```
// --8<-- [end:doctest]
pub fn parse_score(input: &str) -> Result<u16, ScoreError> {
    let score = input.trim().parse().map_err(ScoreError::InvalidNumber)?;
    if in_range(score) {
        Ok(score)
    } else {
        Err(ScoreError::OutOfRange(score))
    }
}

fn in_range(score: u16) -> bool {
    score <= 100
}
// --8<-- [end:api]

// --8<-- [start:unit]
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_score_with_whitespace() {
        assert_eq!(parse_score(" 42 "), Ok(42));
    }

    #[test]
    fn rejects_non_numeric_input() {
        assert!(matches!(
            parse_score("fail"),
            Err(ScoreError::InvalidNumber(_))
        ));
    }

    #[test]
    fn checks_private_range_boundary() {
        assert!(in_range(0));
        assert!(in_range(100));
        assert!(!in_range(101));
    }
}
// --8<-- [end:unit]
