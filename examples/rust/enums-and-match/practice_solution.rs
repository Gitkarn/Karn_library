#[derive(Debug)]
enum Light {
    Red,
    Yellow,
    Green,
}

impl Light {
    fn next(&self) -> Light {
        match self {
            Light::Red => Light::Green,
            Light::Green => Light::Yellow,
            Light::Yellow => Light::Red,
        }
    }

    fn is_stop(&self) -> bool {
        // 도전의 답: Yellow 갈래만 지우면 E0004(non_exhaustive_match.rs와 같은 오류).
        // 대신 _ 갈래를 쓰면 나머지를 모두 받아 컴파일된다.
        match self {
            Light::Red => true,
            _ => false,
        }
    }
}

fn describe(digit: Option<u32>) -> String {
    match digit {
        Some(n) => format!("숫자 {n}"),
        None => String::from("숫자 아님"),
    }
}

fn main() {
    let light = Light::Red;
    println!("{:?} -> {:?}", light, light.next());
    println!("{}", describe('7'.to_digit(10)));
    println!("{}", describe('x'.to_digit(10)));
    println!("{} {}", Light::Red.is_stop(), Light::Yellow.is_stop());
}
