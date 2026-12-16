// main 함수가 프로그램의 시작점이다. 중괄호 안의 문장을 위에서 아래로 실행한다.
fn main() {
    println!("Hello, world!");
    println!("1 + 2 = {}", 1 + 2);

    let language = "Rust"; // let으로 이름에 값을 붙인다(다음 강의에서 자세히)
    println!("안녕, {language}!");
    println!("{} 더하기 {}는 {}", 3, 4, 3 + 4);
}
