fn main() {
    let apples = 3; // 기본은 변경 불가
    let mut total = apples; // mut를 붙이면 값을 바꿀 수 있다
    total += 4;
    println!("apples={apples}, total={total}");

    let spaces = "   "; // 글자 조각(&str)
    let spaces = spaces.len(); // 섀도잉: 같은 이름으로 새 값(숫자)을 만든다
    println!("공백 수: {spaces}");

    let level: u8 = 250; // 0~255만 담는 정수
    println!("{}", level.wrapping_add(10)); // 돌아가기
    println!("{:?}", level.checked_add(10)); // 넘치면 None
    println!("{:?}", level.checked_add(5)); // 맞으면 Some(값)
    println!("{}", level.saturating_add(10)); // 끝에서 멈추기

    println!("{} {}", 7 / 2, 7.0 / 2.0); // 정수끼리는 정수 나눗셈
    let big = 300_i32;
    println!("{} {}", big as u8, 3.99_f64 as i32); // as 변환은 잘라낸다
    let grade = 'A'; // 글자 하나는 작은따옴표
    let passed = true;
    println!("{grade} {passed}");
}
