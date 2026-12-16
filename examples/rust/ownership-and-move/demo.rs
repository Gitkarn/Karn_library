// 버려지는 시점을 눈으로 보려고 만든 표식이다. struct와 impl은 이후 강의에서 배우니
// 지금은 "버려질 때 메시지를 찍는 값"으로만 읽는다.
struct Noisy(&'static str); // &'static str: 코드에 적어 둔 글자 조각을 가리키는 참조

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("{} 버려짐", self.0);
    }
}

fn take(item: Noisy) {
    println!("take 안: {}", item.0);
} // item은 함수가 끝날 때 버려진다

fn main() {
    let n = 5;
    let m = n; // 정수는 Copy라서 n도 그대로 쓸 수 있다
    println!("n={n}, m={m}");

    let s1 = String::from("hello");
    let s2 = s1.clone(); // 힙의 글자까지 복제한다
    let s3 = s1; // 이동: 이제 s1은 쓸 수 없다
    println!("s2={s2}, s3={s3}");

    let a = Noisy("a");
    let b = Noisy("b");
    take(a); // a의 소유권이 take로 이동한다
    println!("take 호출 뒤");
    {
        let c = Noisy("c");
        println!("블록 안: {}", c.0);
    } // c는 여기서 버려진다
    println!("main 끝: {}", b.0);
}
