use lesson_scores::{ScoreError, parse_score};

#[test]
fn accepts_both_endpoints() {
    assert_eq!(parse_score("0"), Ok(0));
    assert_eq!(parse_score(" 100 "), Ok(100));
}

#[test]
fn reports_the_rejected_score() {
    assert_eq!(parse_score("101"), Err(ScoreError::OutOfRange(101)));
}
