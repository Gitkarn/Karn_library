fn main() {
    let age: u8 = "-3".parse().expect("나이는 0~255의 정수");
    println!("{age}");
}
