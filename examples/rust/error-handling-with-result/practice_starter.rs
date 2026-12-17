// 두 글자열 더하기 (뼈대): TODO 부분을 채우세요. 쓰지 않은 값의 경고는 아래 줄이 막는다.
#![allow(unused)]
use std::num::ParseIntError;

fn add_texts(a: &str, b: &str) -> Result<i32, ParseIntError> {
    // TODO 1: a와 b를 각각 parse::<i32>()하되 ?로 실패를 넘기고, 합을 Ok(...)로 돌려주세요(두 변환이 성공하면 합은 i32 범위 안이라고 가정).
    Ok(0)
}

fn describe(a: &str, b: &str) -> String {
    // TODO 2: add_texts(a, b)를 match로 나눠 Ok(n)이면 format!("합 {n}"),
    //         Err(_)이면 String::from("정수가 아님")을 돌려주세요.
    String::new()
}

fn main() {
    println!("{}", describe("20", "22"));
    println!("{}", describe("20", "2x"));
    // 도전: 여기서 add_texts("1", "2")? 를 쓰면 어떤 오류가 날까요? 왜일까요?
}
