fn main() {
    let text = "A한";
    assert_eq!(text.get(..2), None);
    assert_eq!(text.get(..5), None);
    println!("limit=2: {:?}", text.get(..2));
    println!("limit=4: {:?}", text.get(..4));
    println!("limit=5: {:?}", text.get(..5));
}
