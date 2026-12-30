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
    for (label, text) in [("composed", "é"), ("decomposed", "e\u{0301}")] {
        println!(
            "{label}: bytes={} scalars={}",
            text.len(),
            text.chars().count()
        );
    }
    // --8<-- [end:units]

    // --8<-- [start:cases]
    let mixed = "A한e\u{0301}";
    let cases = [
        ("", 5, ""),
        (mixed, 0, ""),
        (mixed, 2, "A"),
        (mixed, 4, "A한"),
        (mixed, 6, "A한e"),
        (mixed, 20, mixed),
    ];
    for (text, limit, expected) in cases {
        let prefix = prefix_within_bytes(text, limit);
        assert_eq!(prefix, expected);
        println!("limit={limit}: {prefix:?}");
    }
    assert_eq!(mixed.get(..4), Some("A한"));
    assert_eq!(mixed.get(..20), None);
    // --8<-- [end:cases]
}
