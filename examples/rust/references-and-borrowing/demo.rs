fn length_of(s: &String) -> usize {
    s.len() // 읽기만 하므로 빌린 참조(&)로 충분하다
}

fn add_bang(s: &mut String) {
    s.push('!'); // 고치려면 변경 가능한 참조(&mut)가 필요하다
}

fn bump(n: &mut i32) {
    *n += 1; // *는 참조가 가리키는 값에 접근한다
}

fn first_word(s: &str) -> &str {
    match s.find(' ') {
        Some(i) => &s[..i], // 0번부터 i번 앞까지의 조각
        None => s,
    }
}

fn main() {
    let mut text = String::from("hello world");
    println!("길이: {}", length_of(&text)); // text는 여전히 main의 것이다
    add_bang(&mut text);
    let word = first_word(&text);
    println!("첫 단어: {word}, 전체: {text}");

    let r1 = &text;
    let r2 = &text; // 읽기 참조는 여러 개 가능
    println!("{r1} {r2}");
    let r3 = &mut text; // r1, r2를 더 쓰지 않으니 이제 &mut 가능
    r3.push('?');
    println!("{text}");

    let mut count = 9;
    bump(&mut count);
    let numbers = [10, 20, 30, 40, 50];
    let middle = &numbers[1..4]; // 배열의 일부를 가리키는 슬라이스
    println!("{count} {middle:?} {}", middle.len());
}
