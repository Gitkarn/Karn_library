// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
fn consume(s: String) -> usize {
    s.len()
}

fn main() {
    let a = 5;
    let b = a;
    assert_eq!(a + b, 10); // Q2: 정수는 Copy라서 대입해도 a가 남는다
    let flag = true;
    let c = 'x';
    let f = 2.5_f64;
    let pair = (1, 'a');
    let (flag2, c2, f2, pair2) = (flag, c, f, pair);
    assert!(flag && flag2 && c == c2 && f == f2 && pair == pair2); // 이론 2: bool·char·f64·Copy끼리의 튜플은 Copy
    let s = String::from("hi");
    let t = s.clone();
    assert_eq!(consume(s), 2); // Q3: s는 consume으로 이동했다
    assert_eq!(t, "hi"); // Q5: clone한 t는 남아 있다
    let mut v = String::from("a");
    let w = v.clone();
    v.push('b');
    assert_eq!((v.as_str(), w.as_str()), ("ab", "a")); // 이론 3: clone은 독립된 복사본
    let words = String::from("hello");
    let again = consume(words.clone()) + consume(words);
    assert_eq!(again, 10); // Q3: 복제해서 넘기면 원본도 쓸 수 있다
    println!("quiz ok");
}
