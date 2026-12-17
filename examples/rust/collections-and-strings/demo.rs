use std::collections::HashMap; // HashMap은 미리 가져와 있지 않아 use로 불러온다

fn main() {
    let mut scores = vec![80, 95]; // vec!는 값을 나열해 Vec<i32>를 만든다
    scores.push(70); // 끝에 추가: scores는 let mut로 선언해야 한다
    println!("{} {:?}", scores.len(), scores);
    println!("{:?} {:?}", scores.get(1), scores.get(10)); // 범위 밖이면 None
    for s in &mut scores {
        *s += 5; // 각 원소를 고친다
    }
    let mut total = 0;
    for s in &scores {
        total += s; // 읽기만 한다
    }
    println!("합계 {total}, 꺼낸 값 {:?}", scores.pop()); // 끝에서 꺼내며 Option

    let mut text = String::from("안녕");
    text.push_str(" Rust"); // 글자 조각을 이어 붙인다
    text.push('!'); // 글자 하나를 붙인다
    println!("{text} 바이트 {} 글자 {}", text.len(), text.chars().count());
    for c in "a안".chars() {
        println!("{c}"); // chars()는 글자(char)를 하나씩 준다
    }

    let mut counts = HashMap::new();
    for word in "b a b c a b".split(' ') { // split(' '): 공백으로 잘라 조각을 하나씩 준다
        // entry(키).or_insert(0): 키가 없을 때만 0을 넣고 값의 &mut를 돌려준다
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut pairs: Vec<_> = counts.iter().collect(); // 순서가 없으니 모아서
    pairs.sort(); // 정렬한 뒤 출력한다
    for (word, n) in pairs {
        println!("{word}: {n}");
    }
    println!("{:?} {:?}", counts.insert("a", 10), counts.get("z"));
}
