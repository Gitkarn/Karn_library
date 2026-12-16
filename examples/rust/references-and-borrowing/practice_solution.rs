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
    // 도전의 답: 숫자(usize)는 값 복사본이라 빌림이 아니므로 clear()해도 오류가 없다.
    // 첫 단어를 &str 조각으로 들고 있다면 E0502가 난다(예시 폴더의 clear_while_slice_alive.rs).
    let len = first_word_len(&sentence);
    sentence.clear();
    println!("{len} {}", sentence.len());
}
