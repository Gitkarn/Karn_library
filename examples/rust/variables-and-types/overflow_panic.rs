fn next_level(level: u8) -> u8 {
    level + 1 // level은 실행할 때 정해지므로 컴파일러가 미리 알 수 없다
}

fn main() {
    let next = next_level(255);
    println!("{next}");
}
