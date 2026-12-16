fn shout(mut text: String) -> String {
    text.push('!');
    text
}

fn main() {
    let word = String::from("hello");
    let backup = word.clone(); // 이동하기 전에 복제본을 남겨 둔다
    let loud = shout(word); // word의 소유권이 shout으로 넘어간다
    println!("{loud} / {backup}");
    // 도전의 답: println!("{word}")는 E0382 (borrow of moved value)
}
