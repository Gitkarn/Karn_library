fn main() {
    let text = "A한e\u{0301}";
    assert_eq!(text.len(), 7);
    assert_eq!(text.chars().count(), 4);
    assert_eq!(
        text.char_indices().collect::<Vec<_>>(),
        [(0, 'A'), (1, '한'), (4, 'e'), (5, '\u{0301}')]
    );
    assert_eq!(text.get(..2), None);
    assert_eq!(text.get(..6), None);
    assert_eq!(text.get(..5), Some("A한e"));
    assert_eq!(text.get(..7), Some(text));
    assert_eq!(text.get(..8), None);
    assert_eq!("".get(..0), Some(""));
    println!("quiz=ok");
}
