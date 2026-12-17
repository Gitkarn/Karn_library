// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
use std::hint::black_box;

fn main() {
    let v = vec![1, 2, 3];
    assert_eq!(v.get(black_box(5)), None); // Q1: get은 범위 밖이면 None(패닉하지 않는다). v[5]는 패닉
    assert!("abc".parse::<i32>().is_err()); // Q2: Err이다(패닉도 컴파일 오류도 아님)
    assert_eq!("abc".parse::<i32>().ok(), None);
    // Q3: 반환 타입이 ()인 함수에서 ?는 E0277이다(question_in_unit_fn.rs가 CI에서 확인).
    // Q4: 사용자가 입력한 글자는 실패가 예상되므로 Result로 돌려준다.
    let input: Result<i32, _> = "twelve".parse::<i32>();
    assert!(matches!(input, Err(_)));
    println!("quiz ok");
}
