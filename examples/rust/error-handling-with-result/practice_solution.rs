// 두 글자열 더하기 (답안)
use std::num::ParseIntError;

fn add_texts(a: &str, b: &str) -> Result<i32, ParseIntError> {
    let x = a.parse::<i32>()?;
    let y = b.parse::<i32>()?;
    Ok(x + y) // 합이 i32 범위를 넘으면 기본(디버그) 빌드에서 패닉한다. 두 변환이 성공했다면 합은 범위 안이라고 가정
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
