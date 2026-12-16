use std::hint::black_box;

fn main() {
    let level: u8 = black_box(255); // 컴파일러가 값을 미리 알 수 없게 한다
    let next = level + 1;
    println!("{next}");
}
