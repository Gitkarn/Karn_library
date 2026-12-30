enum List {
    Empty,
    Node(i32, Box<List>),
}

impl List {
    // --8<-- [start:prepend]
    fn prepend(self, value: i32) -> Self {
        Self::Node(value, Box::new(self))
    }
    // --8<-- [end:prepend]

    // --8<-- [start:stats]
    fn stats(&self) -> (usize, i64) {
        let mut count = 0;
        let mut sum = 0;
        let mut current = self;
        while let Self::Node(value, next) = current {
            count += 1;
            sum += i64::from(*value);
            current = next.as_ref();
        }
        (count, sum)
    }
    // --8<-- [end:stats]
}

// --8<-- [start:drop]
fn drop_iteratively(mut list: List) {
    while let List::Node(_, next) = list {
        list = *next;
    }
}
// --8<-- [end:drop]

fn main() {
    let (count, sum) = List::Empty.stats();
    assert_eq!((count, sum), (0, 0));
    println!("빈 리스트: {count}개, 합계 {sum}");
    drop_iteratively(List::Empty);

    let single = List::Empty.prepend(7);
    assert_eq!(single.stats(), (1, 7));
    let short = single.prepend(-2).prepend(10);
    let (count, sum) = short.stats();
    assert_eq!((count, sum), (3, 15));
    assert_eq!(short.stats(), (count, sum));
    println!("짧은 리스트: {count}개, 합계 {sum}");
    drop_iteratively(short);

    let mut deep = List::Empty;
    for _ in 0..100_000 {
        deep = deep.prepend(1);
    }
    // 검증이 실패해도 패닉 전에 깊은 리스트를 먼저 해제합니다.
    let (count, sum) = deep.stats();
    drop_iteratively(deep);
    assert_eq!((count, sum), (100_000, 100_000));
    println!("깊은 리스트: {count}개, 반복 해제 완료");
}
