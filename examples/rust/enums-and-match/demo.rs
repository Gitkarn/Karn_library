enum Shape {
    Square(u32),                          // 값 하나를 가진 변형
    Rect { width: u32, height: u32 },     // 이름 붙은 필드를 가진 변형
    Dot,                                  // 값이 없는 변형
}

impl Shape {
    fn area(&self) -> u32 {
        match self {
            Shape::Square(side) => side * side,
            Shape::Rect { width, height } => width * height,
            Shape::Dot => 0,
        }
    }
}

fn first_even(numbers: &[i32]) -> Option<i32> {
    for n in numbers {
        if n % 2 == 0 {
            return Some(*n); // 있으면 Some(값)
        }
    }
    None // 없으면 None
}

fn main() {
    let shapes = [Shape::Square(3), Shape::Rect { width: 2, height: 5 }, Shape::Dot];
    for shape in &shapes {
        println!("넓이: {}", shape.area());
    }

    match first_even(&[3, 5, 8, 9]) {
        Some(n) => println!("첫 짝수: {n}"),
        None => println!("짝수 없음"),
    }
    if let Some(n) = first_even(&[1, 3]) {
        println!("첫 짝수: {n}");
    } else {
        println!("짝수 없음");
    }

    for n in [-5, 0, 7] {
        let kind = match n {
            0 => "영",
            x if x < 0 => "음수", // 가드: 조건이 참일 때만 이 갈래
            _ => "양수",          // 나머지 전부
        };
        println!("{n}: {kind}");
    }
}
