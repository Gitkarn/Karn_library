struct Noisy(&'static str); // &'static str: 코드에 적어 둔 글자 조각을 가리키는 참조

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("{} 버려짐", self.0);
    }
}

fn main() {
    let first = Noisy("first");
    let second = Noisy("second");
    let moved = first; // 이동해도 버려지는 시점은 새 소유자(moved)의 스코프 끝이다

    let shadow = Noisy("shadow1");
    println!("{}", shadow.0);
    let shadow = Noisy("shadow2"); // 섀도잉은 앞의 값을 버리지 않는다
    println!("{}", shadow.0);

    let mut slot = Noisy("slot1");
    println!("{}", slot.0);
    slot = Noisy("slot2"); // 다시 대입하면 이전 값이 바로 버려진다
    println!("{}", slot.0);

    drop(second); // drop 함수로 일찍 버릴 수도 있다
    println!("main 끝: {}", moved.0);
}
