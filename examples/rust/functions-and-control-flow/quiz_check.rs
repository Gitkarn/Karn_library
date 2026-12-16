// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
fn double(n: i32) -> i32 {
    n * 2 // Q2: 세미콜론이 없어서 값이 반환된다
}

fn first_over_two() -> i32 {
    let mut i = 0;
    while i < 10 {
        if i > 2 {
            return i; // 조건 i < 10은 참인데 본문의 return이 함수를 끝낸다
        }
        i += 1;
    }
    -1
}

fn main() {
    assert_eq!(double(4), 8);
    let y = {
        let x = 3;
        x + 1
    };
    assert_eq!(y, 4); // 이론 1: 블록의 값은 마지막 식
    let unit = {
        let x = 3;
        let _ = x + 1; // 마지막이 세미콜론으로 끝나는 문장이면 블록의 값은 ()
    };
    assert_eq!(unit, ()); // 이론 1
    let r: Vec<i32> = (1..4).collect();
    assert_eq!(r, [1, 2, 3]); // Q5: 끝은 포함하지 않는다
    let r: Vec<i32> = (1..=4).collect();
    assert_eq!(r, [1, 2, 3, 4]); // Q5: ..= 는 끝을 포함한다
    let down: Vec<i32> = (1..=3).rev().collect();
    assert_eq!(down, [3, 2, 1]); // 이론 3
    assert_eq!((1..1).count(), 0); // 이론 3: 비어 있는 범위
    let mut seen = 0;
    for i in 0..5 {
        if i == 3 {
            break;
        }
        seen += 1;
    }
    assert_eq!(seen, 3); // 이론 3: break는 반복 전체를 끝낸다
    let mut odd_sum = 0;
    for i in 1..=5 {
        if i % 2 == 0 {
            continue;
        }
        odd_sum += i;
    }
    assert_eq!(odd_sum, 9); // Q3: continue는 이번 차례만 건너뛴다
    let mut n = 0;
    let found = loop {
        n += 7;
        if n % 5 == 0 {
            break n;
        }
    };
    assert_eq!(found, 35); // Q4: break 값이 loop의 값이 된다
    let mut count = 0;
    while count < 0 {
        count += 1;
    }
    assert_eq!(count, 0); // 이론 2: 처음부터 거짓이면 한 번도 안 돈다
    assert_eq!(first_over_two(), 3); // 이론 3: 조건이 참이어도 return으로 끝난다
    let c = true;
    let text = String::from("t");
    let unit = if c {
        let _ = 1;
    };
    assert_eq!(unit, ()); // 이론 2: else 없는 if의 값은 ()
    let chosen: &str = if c { &text } else { "literal" };
    assert_eq!(chosen, "t"); // 이론 2: &String이 &str로 맞춰진다
    println!("quiz ok");
}
