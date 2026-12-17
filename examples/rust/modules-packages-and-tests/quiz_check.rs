// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
mod a {
    fn f() -> u32 {
        1
    }

    pub fn g() -> u32 {
        f() + 1
    }

    mod b {
        pub fn h() -> u32 {
            3
        }
    }

    pub fn via_b() -> u32 {
        b::h() // 같은 모듈 a 안에서는 비공개 모듈 b와 그 pub 항목을 쓸 수 있다
    }
}

fn first_digit(text: &str) -> Option<char> {
    let c = text.chars().next()?;
    c.is_ascii_digit().then_some(c)
}

fn main() {
    assert!(!cfg!(test)); // 이론 3: 일반 빌드에서는 cfg(test)가 거짓이라 #[cfg(test)] 모듈은 들어가지 않는다
    assert_eq!(a::g(), 2); // Q2: a::g()만 main에서 부를 수 있다(a::f()와 a::b::h()는 E0603, private_function.rs와 private_module.rs가 CI에서 확인)
    assert_eq!(a::via_b(), 3);
    assert_eq!(first_digit("7x"), Some('7')); // Q1: ?가 Some이면 값을 꺼내 계속
    assert_eq!(first_digit(""), None); // Q1: ?가 None이면 그 자리에서 함수가 끝난다
    // Q3: 패키지 1개, 크레이트 2개는 코드로 확인할 수 없어 임시 cargo 패키지로 따로 확인했다.
    // Q4: 실패한 테스트 하나와 통과한 테스트 하나, 종료 코드 101은 failing_test.test가 CI에서 확인한다.
    println!("quiz ok");
}

#[cfg(test)]
mod tests {
    #[test]
    fn cfg_test_is_true_in_the_test_build() {
        assert!(cfg!(test)); // 이론 3: 테스트 빌드(rustc --test, cargo test)에서는 cfg(test)가 참이다
    }
}
