fn add(a: i32, b: i32) -> i32 {
    a - b // 일부러 넣은 버그: 더하기가 아니라 빼기
}

fn main() {
    println!("{}", add(2, 3));
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds_two_and_three() {
        assert_eq!(add(2, 3), 5);
    }

    #[test]
    fn adds_zeros() {
        assert_eq!(add(0, 0), 0);
    }
}
