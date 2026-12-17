// 두 글자열 더하기 (답안)
use std::num::ParseIntError;

fn add_texts(a: &str, b: &str) -> Result<i32, ParseIntError> {
    let x = a.parse::<i32>()?;
    let y = b.parse::<i32>()?;
    Ok(x + y)
}

fn describe(a: &str, b: &str) -> String {
    match add_texts(a, b) {
        Ok(n) => format!("합 {n}"),
        Err(_) => String::from("정수가 아님"),
    }
}

fn main() {
    println!("{}", describe("20", "22"));
    println!("{}", describe("20", "2x"));
}
