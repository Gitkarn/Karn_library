use std::hint::black_box;

fn main() {
    let v = vec![10, 20, 30];
    let i = black_box(5); // 실행 중에 정해지는 위치
    println!("{}", v[i]);
}
