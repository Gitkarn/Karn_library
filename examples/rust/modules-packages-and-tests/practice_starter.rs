// 온도 변환 모듈 (뼈대): TODO 부분을 채우세요. 쓰지 않은 값의 경고는 아래 줄이 막는다.
#![allow(unused)]

mod temperature {
    // TODO 1: main이 부를 수 있게 이 함수를 pub으로 바꾸세요.
    fn to_fahrenheit(celsius: i32) -> i32 {
        celsius * 9 / 5 + 32
    }

    // TODO 2: 여기에 #[cfg(test)] mod tests { ... }를 만들고 use super::*; 아래에 #[test] 함수 둘을 쓰세요.
    //         to_fahrenheit(0)은 32, to_fahrenheit(100)은 212입니다(assert_eq!).
}

fn main() {
    // TODO 1을 끝낸 뒤 아래 두 줄의 주석(//)을 지우세요.
    // println!("{}", temperature::to_fahrenheit(100));
    // println!("{}", temperature::to_fahrenheit(-40));
}
