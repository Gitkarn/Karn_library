enum List {
    Empty,
    Node(i32, Box<List>),
}

fn main() {
    let list = List::Node(10, Box::new(List::Empty));
    if let List::Node(value, next) = &list {
        assert!(matches!(next.as_ref(), List::Empty));
        println!("첫 값: {value}, 다음은 빈 리스트");
    }
}
