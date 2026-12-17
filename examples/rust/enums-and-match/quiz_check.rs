// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
use std::hint::black_box;

enum Shape {
    Square(u32),
    Rect { width: u32, height: u32 },
    Dot,
}

#[derive(Debug)]
struct P {
    x: u32,
}

fn area(shape: &Shape) -> u32 {
    match shape {
        Shape::Square(side) => side * side,
        Shape::Rect { width, height } => width * height,
        Shape::Dot => 0,
    }
}

fn first_even(numbers: &[i32]) -> Option<i32> {
    for n in numbers {
        if n % 2 == 0 {
            return Some(*n);
        }
    }
    None
}

fn sign(n: i32) -> &'static str {
    match n {
        x if x > 0 => "positive",
        x if x <= 0 => "not positive",
        _ => "unreachable in practice", // Q3: 가드만으로는 완전하지 않아 _가 있어야 컴파일된다
    }
}

fn main() {
    let p = P { x: 1 };
    assert_eq!(p.x, 1);
    assert_eq!(format!("{p:?}"), "P { x: 1 }"); // Q1: {:?}는 한 줄
    assert_eq!(format!("{p:#?}"), "P {\n    x: 1,\n}"); // Q1: {:#?}는 필드마다 줄을 나눈다
    assert_eq!(area(&Shape::Square(3)), 9); // Q2
    assert_eq!(area(&Shape::Rect { width: 2, height: 5 }), 10);
    assert_eq!(area(&Shape::Dot), 0);
    assert_eq!(sign(black_box(3)), "positive"); // Q3
    assert_eq!(sign(black_box(0)), "not positive");
    assert_eq!(first_even(&[1, 3]), None); // Q5: 없으면 None이라 unwrap()하면 패닉(unwrap_none.rs)
    assert_eq!(first_even(&[3, 8, 9]), Some(8));
    let a: Option<i32> = Some(1);
    assert_eq!(a.map(|v| v + 1), Some(2)); // Q4: Option<i32>에 바로 더할 수는 없다(E0369)
    let mut hits = 0; // if let 예
    if let Some(n) = first_even(&[3, 5, 8]) {
        hits += n; // if let: Some이면 이 블록
    } else {
        hits = -1;
    }
    assert_eq!(hits, 8);
    let code = black_box(404);
    let msg = match code {
        200 => "ok",
        other => if other == 404 { "missing" } else { "other" }, // 변수 바인딩은 나머지를 모두 받는다
    };
    assert_eq!(msg, "missing");
    println!("quiz ok");
}
