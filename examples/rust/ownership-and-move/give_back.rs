struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("{} 버려짐", self.0);
    }
}

fn pass_through(item: Noisy) -> Noisy {
    println!("함수 안: {}", item.0);
    item // 돌려주면 소유권이 호출한 쪽으로 돌아간다
}

fn main() {
    let a = Noisy("a");
    let a = pass_through(a);
    println!("호출 뒤: {}", a.0);
}
