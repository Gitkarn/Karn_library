// 배수의 합 (뼈대): TODO 부분을 채우세요. 아직 쓰지 않은 값 때문에 나는 경고를 이 줄이 끈다.
#![allow(unused)]

fn sum_of_multiples(limit: u32, k: u32) -> u32 {
    let mut total = 0;
    // TODO 1: for i in 1..=limit 로 돌며 i가 k의 배수(i % k == 0)일 때만 total에 더하세요.
    total
}

fn main() {
    println!("1~10 중 3의 배수의 합: {}", sum_of_multiples(10, 3));
    // TODO 2: 1~20 중 5의 배수의 합을 같은 함수로 구해 출력하세요.
    // 도전: while 로도 같은 함수를 만들어 보세요. 반복 변수를 직접 1씩 올려야 합니다.
}
