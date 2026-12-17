// 같은 파일 안의 모듈, pub, use, 단위 테스트
mod shop {
    fn tax(price: u32) -> u32 { // pub이 없다: shop과 그 안의 모듈에서만 부를 수 있다
        price / 10
    }

    pub fn total(price: u32) -> u32 { // pub: shop 밖에서도 부를 수 있다
        price + tax(price)
    }

    pub mod coupon {
        pub fn apply(price: u32) -> u32 {
            let discounted = price - 5;
            discounted + super::tax(discounted) // super: 부모 모듈 shop. 자식은 부모의 비공개 tax도 쓴다
        }
    }

    #[cfg(test)] // 테스트 빌드(cargo test, rustc --test)에서만 컴파일된다
    mod tests {
        use super::*; // 부모 shop의 항목을 가져온다. 비공개 tax도 자손이라 보인다

        #[test]
        fn tax_is_ten_percent() {
            assert_eq!(tax(200), 20);
        }

        #[test]
        fn total_adds_tax() {
            assert_eq!(total(200), 220);
        }

        #[test]
        fn coupon_takes_five() {
            assert_eq!(coupon::apply(200), 214);
        }
    }
}

use shop::coupon; // 경로를 짧은 이름으로 가져온다

fn main() {
    println!("{}", shop::total(200));
    println!("{}", coupon::apply(200));
}
