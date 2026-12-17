// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
use std::collections::HashMap;
use std::hint::black_box;

fn main() {
    let v = vec![1, 2, 3];
    let mut which = "else";
    if let Some(_) = v.get(5) {
        which = "if";
    }
    assert_eq!(which, "else"); // Q1: 범위 밖 get은 None이라 else
    assert_eq!(v.get(1), Some(&2));
    assert!(v.get(black_box(5)).is_none()); // Q2: v[5]는 실행 중 패닉이고(index_out_of_bounds.rs) get은 None

    let mut w = vec![1, 2, 3];
    let first = w[0]; // 값을 복사해 두면 빌림이 아니라서 push가 된다(Q3은 &w[0]를 들고 있을 때만 E0502)
    w.push(4);
    assert_eq!((first, w.len()), (1, 4));

    let s = String::from("hello");
    assert_eq!(s.chars().nth(0), Some('h')); // Q4: s[0]은 E0277이라 chars().nth(0)을 쓴다
    assert_eq!(s.as_bytes()[0], b'h');
    assert_eq!(("가".chars().nth(0), "".chars().nth(0)), (Some('가'), None)); // Q4: 비어 있으면 None
    let combined = "e\u{301}"; // e와 결합 악센트: 사람에게는 한 글자
    assert_eq!((combined.len(), combined.chars().count()), (3, 2));

    let mut m = HashMap::new();
    assert_eq!(m.insert("k", 1), None); // Q5: 처음 넣으면 None
    assert_eq!(m.insert("k", 2), Some(1)); // Q5: 이미 있으면 이전 값
    assert_eq!(m.get("k"), Some(&2));
    *m.entry("k").or_insert(100) += 1; // 있으면 기존 값(2)을 그대로 두고 &mut를 준다
    assert_eq!(m["k"], 3);
    println!("quiz ok");
}
