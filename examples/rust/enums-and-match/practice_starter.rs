// 신호등과 숫자 (뼈대): TODO 부분을 채우세요. 쓰지 않은 값의 경고는 아래 줄이 막는다.
#![allow(unused)]

#[derive(Debug)]
enum Light {
    Red,
    Yellow,
    Green,
}

impl Light {
    fn next(&self) -> Light {
        // TODO 1: match로 Red -> Green, Green -> Yellow, Yellow -> Red 를 돌려주세요.
        Light::Red
    }
}

fn describe(digit: Option<u32>) -> String {
    // TODO 2: Some(n)이면 format!("숫자 {n}"), None이면 String::from("숫자 아님")을 돌려주세요.
    String::new()
}

fn main() {
    let light = Light::Red;
    println!("{:?} -> {:?}", light, light.next());
    println!("{}", describe('7'.to_digit(10))); // char::to_digit은 Option<u32>를 돌려준다
    println!("{}", describe('x'.to_digit(10)));
    // 도전: TODO 1의 match에서 Yellow 갈래를 지우면 어떤 오류가 날까요? 지운 자리에 _ 갈래를 쓰면요?
}
