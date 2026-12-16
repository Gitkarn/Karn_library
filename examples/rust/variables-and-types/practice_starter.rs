// 온도 변환기 (뼈대): TODO 부분을 채우세요.
fn main() {
    let celsius = 100.0;
    let fahrenheit = celsius; // TODO 1: 섭씨 * 9.0 / 5.0 + 32.0 으로 바꾸세요.
    println!("{celsius}도 = {fahrenheit:.1}도");

    let level: u8 = 250;
    // TODO 2: level.checked_add(10) 의 결과를 {:?} 로 출력하세요.
    println!("level = {level}");
    // TODO 3: let fahrenheit = ...; 로 섀도잉해 fahrenheit as i32 (정수) 를 만들고 출력하세요.
    // 도전: level 을 250 대신 245 로 바꾸면 TODO 2의 결과가 어떻게 달라질지 예측하세요.
}
