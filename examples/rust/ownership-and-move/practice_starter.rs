// 소유권 주고받기 (뼈대): TODO 부분을 채우세요.
fn shout(text: String) -> String {
    // TODO 1: text에 느낌표를 붙이려면 매개변수에 mut가 필요합니다. text.push('!') 한 뒤 돌려주세요.
    text
}

fn main() {
    let word = String::from("hello");
    // TODO 2: word를 shout에 넘기기 전에 word.clone()을 backup에 보관하세요.
    let loud = shout(word);
    println!("{loud}");
    // TODO 3: 같은 줄에 backup도 함께 출력하세요(clone을 하지 않았다면 어떤 오류가 날지 예측해 보세요).
    // 도전: word를 이미 이동한 뒤에 println!("{word}")를 쓰면 어떤 오류 코드가 나올까요? (실행하지 마세요)
}
