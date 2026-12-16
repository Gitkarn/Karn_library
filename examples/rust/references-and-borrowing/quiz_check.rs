// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
use std::hint::black_box;

fn total(v: &[i32]) -> i32 {
    v.iter().sum()
}

fn head(s: &str) -> &str {
    &s[..2]
}

fn str_len(s: &str) -> usize {
    s.len()
}

fn main() {
    let mut s = String::from("hi");
    let r1 = &s;
    let r2 = &s;
    assert_eq!((r1.len(), r2.len()), (2, 2)); // 이론 2: 읽기 참조는 여러 개
    s.push('!'); // r1, r2를 더 쓰지 않으므로 고칠 수 있다(Q2: 마지막 사용 기준)
    let m = &mut s;
    m.push('?');
    assert_eq!(s, "hi!?");
    let mut n = 1;
    {
        let p = &mut n;
        *p += 10; // 이론 2: *p는 가리키는 값
    }
    assert_eq!(n, 11);
    let a = [10, 20, 30, 40, 50];
    assert_eq!(total(&a[1..3]), 50); // Q3: 슬라이스는 끝을 포함하지 않는다
    assert_eq!(&a[..2], [10, 20]);
    assert_eq!(&a[3..], [40, 50]);
    let hello = "안녕 하세요";
    assert_eq!(hello.len(), 16); // Q4: len은 글자 수가 아니라 바이트 수
    assert_eq!(hello.chars().count(), 6);
    assert_eq!(&hello[0..3], "안"); // 한글 한 글자는 3바이트
    let idx = black_box(1);
    assert!(!hello.is_char_boundary(idx)); // Q4: 1은 글자 중간이라 hello[0..1]은 패닉
    assert_eq!(&"hello"[1..3], "el");
    let owned = String::from("abc");
    let borrowed: &str = &owned; // Q5: &String은 &str 자리에 들어간다
    assert_eq!(borrowed, "abc");
    assert_eq!((str_len("abc"), str_len(&owned)), (3, 3)); // Q5: 리터럴과 String 모두 넘길 수 있다
    let mut t = String::from("hello");
    let piece = head(&t);
    let first_len = piece.len(); // 조각을 마지막으로 읽은 뒤에는 clear()가 컴파일된다
    t.clear();
    assert_eq!((first_len, t.len()), (2, 0));
    println!("quiz ok");
}
