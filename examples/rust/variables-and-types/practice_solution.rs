fn main() {
    let celsius = 100.0;
    let fahrenheit = celsius * 9.0 / 5.0 + 32.0;
    println!("{celsius}도 = {fahrenheit:.1}도");

    let level: u8 = 250;
    println!("{:?}", level.checked_add(10));
    println!("level = {level}");
    let fahrenheit = fahrenheit as i32;
    println!("정수로 바꾸면 {fahrenheit}");
    println!("{:?}", 245_u8.checked_add(10)); // 도전: 245 + 10 = 255 라서 Some(255)
}
