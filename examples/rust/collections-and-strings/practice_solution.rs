use std::collections::HashMap;
use std::hint::black_box;

fn largest(numbers: &[i32]) -> Option<i32> {
    let mut best = None;
    for &n in numbers { // &n 패턴은 참조 &i32에서 값 n(i32)을 꺼낸다
        match best {
            Some(b) if b >= n => {} // 지금까지의 최댓값이 더 크거나 같으면 그대로
            _ => best = Some(n),
        }
    }
    best
}

fn count_chars(text: &str) -> HashMap<char, u32> {
    let mut counts = HashMap::new();
    for c in text.chars() {
        *counts.entry(c).or_insert(0) += 1;
    }
    counts
}

fn main() {
    println!("가장 큰 값: {:?}", largest(&[3, 9, 4]));
    println!("가장 큰 값: {:?}", largest(&[]));
    let counts = count_chars("banana");
    let mut pairs: Vec<_> = counts.iter().collect();
    pairs.sort();
    for (c, n) in pairs {
        println!("{c}: {n}");
    }
    // 도전의 답: 비어 있는 Vec에서 get(0)은 None이고 v[0]은 실행 중 패닉이다.
    let empty: Vec<i32> = Vec::new();
    println!("{:?}", empty.get(black_box(0)));
}
