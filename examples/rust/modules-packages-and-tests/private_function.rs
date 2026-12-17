mod shop {
    fn tax(price: u32) -> u32 {
        price / 10
    }

    pub fn total(price: u32) -> u32 {
        price + tax(price)
    }
}

fn main() {
    println!("{}", shop::total(200));
    println!("{}", shop::tax(200)); // tax는 pub이 아니라서 shop 밖의 main은 쓸 수 없다
}
