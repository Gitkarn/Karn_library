// 단어 길이와 초기화 (뼈대): TODO 부분을 채우세요. 아직 쓰지 않은 값 때문에 나는 경고를 아래 줄이 끈다.
#![allow(unused)]

fn first_word_len(s: &str) -> usize {
    // TODO 1: s.find(' ') 로 첫 공백의 위치를 찾아, 있으면 그 위치를 없으면 s.len()을 돌려주세요.
    s.len()
}

fn reset_to_zero(n: &mut u32) {
    // TODO 2: *n = 0; 으로 가리키는 값을 0으로 바꾸세요.
}

fn main() {
    let sentence = String::from("borrow checker");
    println!("첫 단어 길이: {}", first_word_len(&sentence));
    let mut score = 42;
    reset_to_zero(&mut score);
    println!("score = {score}");
    // 도전: 첫 단어의 길이(숫자)를 담고 sentence.clear() 뒤에 쓰면 오류일까요? &str 조각을 담아 clear() 뒤에 읽으면요? 앞에서 마지막으로 읽으면요?
}
