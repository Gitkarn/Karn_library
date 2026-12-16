fn sum_of_multiples(limit: u32, k: u32) -> u32 {
    let mut total = 0;
    for i in 1..=limit {
        if i % k == 0 {
            total += i;
        }
    }
    total
}

fn sum_of_multiples_while(limit: u32, k: u32) -> u32 {
    let (mut total, mut i) = (0, 1);
    while i <= limit {
        if i % k == 0 {
            total += i;
        }
        i += 1; // 직접 올리지 않으면 끝나지 않는다
    }
    total
}

fn main() {
    println!("1~10 중 3의 배수의 합: {}", sum_of_multiples(10, 3));
    println!("1~20 중 5의 배수의 합: {}", sum_of_multiples(20, 5));
    println!("while 버전: {}", sum_of_multiples_while(10, 3));
}
