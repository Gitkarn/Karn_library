// Result와 ?: 글자열을 정수로 바꾸고, 실패하면 호출한 쪽에 넘긴다.
fn half(text: &str) -> Result<i32, std::num::ParseIntError> {
    let n = text.trim().parse::<i32>()?; // Err이면 그 Err를 돌려주며 여기서 함수가 끝난다
    Ok(n / 2)
}

fn first_initial(words: &[&str]) -> Option<char> {
    let word = words.first()?; // None이면 None을 돌려주며 여기서 함수가 끝난다
    word.chars().next()
}

fn main() {
    for text in ["84", " 7 ", "x1"] {
        match half(text) {
            Ok(v) => println!("{text:?} -> {v}"),
            Err(_) => println!("{text:?} 은(는) 정수가 아님"),
        }
    }
    println!("{:?}", first_initial(&["rust", "go"]));
    println!("{:?}", first_initial(&[]));
    // 같은 글자라도 바꿀 타입에 따라 성공과 실패가 갈린다(u8은 0~255).
    println!("{} {}", "300".parse::<i32>().is_ok(), "300".parse::<u8>().is_ok());
    let n = "21".parse::<i32>().expect("고정된 글자는 정수"); // 틀릴 수 없는 예제라 expect
    println!("{}", n * 2);
}
