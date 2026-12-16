// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
use std::hint::black_box;

fn main() {
    let x = 5;
    assert_eq!(std::mem::size_of_val(&x), 4); // 이론 2: 정수 리터럴의 기본 타입은 i32(4바이트)
    let y = 2.5;
    assert_eq!(std::mem::size_of_val(&y), 8); // 이론 2: 소수 리터럴의 기본은 f64(8바이트)
    assert_eq!(-7 / 2, -3); // 이론 2: 정수 나눗셈은 0 쪽으로 버린다
    assert_eq!(-7 % 3, -1); // 이론 2: 나머지의 부호는 왼쪽 값을 따른다
    assert_eq!(300_i32 as u8, 44); // 이론 3: as는 아래 8비트만 남긴다
    assert_eq!(-1_i32 as u32, 4_294_967_295); // 이론 2: 부호 있는 정수를 부호 없는 정수로 바꾸면 크게 돌아간다
    assert_eq!(3.99_f64 as i32, 3); // 이론 2: 소수 버림
    assert_eq!(-3.99_f64 as i32, -3); // 이론 2: 0 쪽으로 버린다(내림이 아니다)
    assert_eq!(1e20_f64 as i32, i32::MAX); // 이론 2: 범위를 넘으면 끝 값에서 멈춘다
    assert_eq!(f64::NAN as i32, 0); // 이론 2: NaN은 0
    let a: u8 = black_box(200);
    assert_eq!(a.wrapping_add(100), 44); // Q3: 돌아가기 (300 - 256)
    assert_eq!(a.checked_add(100), None); // Q3: 넘치면 None
    assert_eq!(a.checked_add(55), Some(255)); // Q3: 맞으면 Some
    assert_eq!(a.saturating_add(100), 255); // Q3: 끝에서 멈춤
    assert_eq!(a.overflowing_add(100), (44, true)); // Q3: (돌아간 값, 넘쳤는가)
    assert_eq!(i32::MAX.wrapping_add(1), i32::MIN); // Q4: 최댓값 + 1은 최솟값으로 돌아간다(릴리스 빌드와 같은 결과)
    assert_eq!((u8::MAX, i8::MIN, i8::MAX), (255, -128, 127)); // 이론 2: 범위
    assert_eq!(std::mem::size_of::<char>(), 4); // 이론 2: char는 4바이트
    let s = "   ";
    let s = s.len(); // 이론 1: 섀도잉은 타입도 바꿀 수 있다
    assert_eq!(s, 3);
    let x = 5;
    let x = x * 2;
    let inner = {
        let x = x + 1;
        x
    };
    assert_eq!((inner, x), (11, 10)); // Q2: 블록 안의 섀도잉은 블록이 끝나면 사라진다
    println!("quiz ok");
}
