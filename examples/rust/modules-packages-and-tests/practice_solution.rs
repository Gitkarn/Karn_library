// 온도 변환 모듈 (답안)
mod temperature {
    pub fn to_fahrenheit(celsius: i32) -> i32 {
        celsius * 9 / 5 + 32
    }

    #[cfg(test)]
    mod tests {
        use super::*;

        #[test]
        fn freezing_point() {
            assert_eq!(to_fahrenheit(0), 32);
        }

        #[test]
        fn boiling_point() {
            assert_eq!(to_fahrenheit(100), 212);
        }
    }
}

fn main() {
    println!("{}", temperature::to_fahrenheit(100));
    println!("{}", temperature::to_fahrenheit(-40));
}
