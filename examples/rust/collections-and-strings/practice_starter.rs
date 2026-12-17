// 최댓값과 글자 세기 (뼈대): TODO 부분을 채우세요. 쓰지 않은 값의 경고는 아래 줄이 막는다.
#![allow(unused)]
use std::collections::HashMap;

fn largest(numbers: &[i32]) -> Option<i32> {
    // TODO 1: for로 돌며 가장 큰 값을 찾아 Some(값)으로, 비어 있으면 None으로 돌려주세요.
    None
}

fn count_chars(text: &str) -> HashMap<char, u32> {
    let mut counts = HashMap::new();
    // TODO 2: text.chars()를 돌며 *counts.entry(c).or_insert(0) += 1; 로 글자마다 센다.
    counts
}

fn main() {
    println!("가장 큰 값: {:?}", largest(&[3, 9, 4]));
    println!("가장 큰 값: {:?}", largest(&[]));
    let counts = count_chars("banana");
    let mut pairs: Vec<_> = counts.iter().collect();
    pairs.sort(); // 해시맵의 순서는 정해져 있지 않으니 정렬한 뒤 출력한다
    for (c, n) in pairs {
        println!("{c}: {n}");
    }
    // 도전: 비어 있는 Vec에서 v[0]과 v.get(0)은 각각 어떻게 될까요?
}
