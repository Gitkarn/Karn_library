struct Pair<T> {
    first: T,
    second: T,
}

impl<T> Pair<T> {
    fn new(first: T, second: T) -> Self {
        Self { first, second }
    }
}

fn main() {
    let quantities = Pair::new(12_i32, 8);
    let labels = Pair::new(String::from("pickup"), String::from("stock"));

    // 1~2단계에서 필드 접근을 메서드 호출로 바꿉니다.
    println!("number={}", quantities.first);
    println!("label={}", labels.first);
    println!("other={} / {}", quantities.second, labels.second);

    // 3단계에서 labels를 큐에 옮깁니다.
}
