// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
fn main() {
    assert_eq!(format!("{} + {}", 1, 2), "1 + 2"); // Q3: {} 는 인자를 순서대로 채운다
    let name = "cargo";
    assert_eq!(format!("{name}!"), "cargo!"); // Q3: {이름} 은 같은 이름의 변수를 쓴다
    assert_eq!(format!("{}", 1 + 2), "3"); // Q3: {} 안에 식의 계산 결과가 들어간다
    assert_eq!(format!("{{}}"), "{}"); // 이론 3: 중괄호 글자 자체는 두 번 쓴다
    println!("quiz ok");
}
