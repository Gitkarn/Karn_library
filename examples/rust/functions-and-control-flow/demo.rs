fn square(n: i32) -> i32 {
    n * n // 세미콜론이 없는 마지막 식의 값이 반환값이다
}

fn is_even(n: i32) -> bool {
    if n % 2 == 0 {
        return true; // return은 함수를 즉시 끝낸다
    }
    false
}

fn sum_to(n: u32) -> u32 {
    let mut total = 0;
    for i in 1..=n {
        total += i;
    }
    total
}

fn main() {
    let block = {
        let x = 3;
        x + 1 // 블록도 식이라 마지막 식의 값이 블록의 값이 된다
    };
    println!("{} {block}", square(5));
    let label = if is_even(7) { "짝수" } else { "홀수" };
    println!("7은 {label}");
    println!("1부터 10까지의 합: {}", sum_to(10));

    let (mut n, mut steps) = (100, 0);
    let halved = loop {
        n /= 2;
        steps += 1;
        if n < 5 {
            break steps; // loop는 break로 값을 내보낼 수 있다
        }
    };
    println!("100이 5 미만이 되기까지 반으로 줄인 횟수: {halved}");

    let mut count = 3;
    while count > 0 {
        print!("{count} ");
        count -= 1;
    }
    println!("발사!");
    for i in (1..=6).rev() {
        if i % 2 == 1 {
            continue; // 홀수는 건너뛴다
        }
        print!("{i} ");
    }
    println!("끝");
}
