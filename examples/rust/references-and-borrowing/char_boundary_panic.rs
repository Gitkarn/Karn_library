use std::hint::black_box;

fn main() {
    let greeting = "안녕"; // 한글 한 글자는 3바이트
    let end = black_box(1); // 글자 중간(1번째 바이트)
    println!("{}", &greeting[0..end]);
}
