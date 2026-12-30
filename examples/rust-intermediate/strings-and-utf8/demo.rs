// --8<-- [start:prefix]
fn prefix_within_bytes(text: &str, max_bytes: usize) -> &str {
    let mut end = 0;
    for (offset, ch) in text.char_indices() {
        let next_end = offset + ch.len_utf8();
        if next_end > max_bytes {
            break;
        }
        end = next_end;
    }
    text.get(..end).expect("end is a UTF-8 boundary")
}
// --8<-- [end:prefix]

fn main() {
    // --8<-- [start:units]
    for text in ["A", "한", "e\u{0301}"] {
        let scalars: Vec<_> = text
            .chars()
            .map(|ch| format!("U+{:04X}", ch as u32))
            .collect();
        println!("{text:?}: bytes={} scalars={scalars:?}", text.len());
    }
    // --8<-- [end:units]

    // --8<-- [start:boundaries]
    let text = "A한e\u{0301}";
    for (offset, ch) in text.char_indices() {
        println!("start={offset} U+{:04X} width={}", ch as u32, ch.len_utf8());
    }
    // --8<-- [end:boundaries]
    for limit in [0, 2, 4, 6, 7, 20] {
        println!("limit={limit}: {:?}", prefix_within_bytes(text, limit));
    }
}

#[cfg(test)]
mod tests {
    use super::prefix_within_bytes;

    #[test]
    fn empty_and_zero_limit() {
        assert_eq!(prefix_within_bytes("", 0), "");
        assert_eq!(prefix_within_bytes("", usize::MAX), "");
        assert_eq!(prefix_within_bytes("한", 0), "");
    }

    #[test]
    fn exact_middle_and_beyond_limits() {
        let text = "A한e\u{0301}";
        let expected = ["", "A", "A", "A", "A한", "A한e", "A한e", text, text];
        for (limit, want) in expected.into_iter().enumerate() {
            assert_eq!(prefix_within_bytes(text, limit), want);
        }
        assert_eq!(prefix_within_bytes(text, usize::MAX), text);
    }

    #[test]
    fn four_byte_scalar() {
        assert_eq!(prefix_within_bytes("🦀A", 3), "");
        assert_eq!(prefix_within_bytes("🦀A", 4), "🦀");
    }
}
