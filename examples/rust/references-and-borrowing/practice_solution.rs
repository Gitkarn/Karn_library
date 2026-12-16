fn first_word_len(s: &str) -> usize {
    match s.find(' ') {
        Some(i) => i,
        None => s.len(),
    }
}

fn reset_to_zero(n: &mut u32) {
    *n = 0;
}

fn main() {
    let mut sentence = String::from("borrow checker");
    println!("첫 단어 길이: {}", first_word_len(&sentence));
    let mut score = 42;
    reset_to_zero(&mut score);
    println!("score = {score}");
    // 도전의 답: 숫자(usize)는 값이라 빌림이 아니므로 clear() 뒤에 써도 오류가 없다.
    // &str 조각은 clear() 뒤에 읽으면 E0502(예제 폴더의 clear_while_slice_alive.rs)이고,
    // clear() 앞에서 마지막으로 읽으면 컴파일된다(quiz_check.rs의 head 예).
    let len = first_word_len(&sentence);
    sentence.clear();
    println!("{len} {}", sentence.len());
}
