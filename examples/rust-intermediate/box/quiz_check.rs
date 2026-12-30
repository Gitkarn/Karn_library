enum Chain {
    End,
    Link(Box<Chain>),
}

fn main() {
    let first_owner = Box::new(7);
    let second_owner = first_owner;
    assert_eq!(*second_owner.as_ref(), 7);

    let chain = Chain::Link(Box::new(Chain::Link(Box::new(Chain::End))));
    for _ in 0..2 {
        let mut current = &chain;
        let mut count = 0;
        while let Chain::Link(next) = current {
            count += 1;
            current = next.as_ref();
        }
        assert_eq!(count, 2);
    }
    println!("이동 후 빌림, 간접 참조, 반복 순회 확인");
}
