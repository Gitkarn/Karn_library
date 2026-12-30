use std::collections::HashMap;

/// Counts runs of Unicode alphanumeric characters and sorts by count
/// descending, then by word ascending. Only ASCII letter case is folded.
///
/// ```
/// use word_frequency::word_frequencies;
///
/// assert_eq!(
///     word_frequencies("Rust, RUST 한글"),
///     vec![("rust".to_owned(), 2), ("한글".to_owned(), 1)],
/// );
/// ```
pub fn word_frequencies(text: &str) -> Vec<(String, usize)> {
    let counts = count_words(text);
    sort_counts(counts)
}

// --8<-- [start:count]
fn count_words(text: &str) -> HashMap<String, usize> {
    let mut counts = HashMap::new();
    for word in text.split(|ch: char| !ch.is_alphanumeric()) {
        if !word.is_empty() {
            *counts.entry(word.to_ascii_lowercase()).or_insert(0) += 1;
        }
    }
    counts
}
// --8<-- [end:count]

// --8<-- [start:sort]
fn sort_counts(counts: HashMap<String, usize>) -> Vec<(String, usize)> {
    let mut entries: Vec<_> = counts.into_iter().collect();
    entries.sort_unstable_by(|(left_word, left_count), (right_word, right_count)| {
        right_count
            .cmp(left_count)
            .then_with(|| left_word.cmp(right_word))
    });
    entries
}
// --8<-- [end:sort]

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sorts_by_count_then_word() {
        assert_eq!(
            word_frequencies("kiwi Rust, RUST 한글 한글 42"),
            [
                ("rust".to_owned(), 2),
                ("한글".to_owned(), 2),
                ("42".to_owned(), 1),
                ("kiwi".to_owned(), 1),
            ]
        );
    }

    #[test]
    fn ignores_empty_tokens() {
        assert!(word_frequencies("").is_empty());
        assert!(word_frequencies("!? 🦀\n").is_empty());
    }

    #[test]
    fn preserves_non_ascii_case_and_splits_at_combining_acute() {
        assert_eq!(
            word_frequencies("É, é, e\u{301}"),
            [
                ("e".to_owned(), 1),
                ("É".to_owned(), 1),
                ("é".to_owned(), 1)
            ]
        );
    }
}
