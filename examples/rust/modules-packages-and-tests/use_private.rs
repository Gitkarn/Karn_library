mod shop {
    fn tax(price: u32) -> u32 {
        price / 10
    }

    pub fn total(price: u32) -> u32 {
        price + tax(price)
    }
}

use shop::tax; // use는 이름을 줄여 줄 뿐 공개 범위를 바꾸지 않는다

fn main() {
    println!("{} {}", shop::total(200), tax(200));
}
