enum List {
    Empty,
    Node(i32, Box<List>),
}

fn main() {
    let list = List::Node(10, Box::new(List::Empty));
    // 1. prepend를 추가해 테스트할 리스트를 만드세요.
    // 2. 개수와 합을 계산하되 리스트를 빌려서 순회하세요.
    // 3. 리스트를 소유해 한 노드씩 반복해서 해제하세요.
    if let List::Node(value, next) = &list {
        println!(
            "첫 값: {value}, 끝인가: {}",
            matches!(next.as_ref(), List::Empty)
        );
    }
}
