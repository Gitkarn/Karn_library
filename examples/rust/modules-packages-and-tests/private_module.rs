mod shop {
    mod inner {
        pub fn greeting() -> &'static str { // 함수는 pub이지만
            "hello"
        }
    }

    pub fn open() -> &'static str {
        inner::greeting()
    }
}

fn main() {
    println!("{}", shop::open());
    println!("{}", shop::inner::greeting()); // 모듈 inner가 pub이 아니라서 경로가 막힌다
}
