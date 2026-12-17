#[derive(Debug)] // {:?}로 필드째 출력하려면 필요하다
struct Rectangle {
    width: u32,
    height: u32,
}

struct Meters(f64); // 튜플 구조체: 필드 이름 없이 .0 으로 접근한다

impl Rectangle {
    fn new(width: u32, height: u32) -> Self {
        Rectangle { width, height } // 변수 이름이 필드 이름과 같으면 줄여 쓴다
    }

    fn area(&self) -> u32 {
        self.width * self.height // 읽기만: &self
    }

    fn widen(&mut self, extra: u32) {
        self.width += extra; // 필드를 고침: &mut self
    }

    fn into_pair(self) -> (u32, u32) {
        (self.width, self.height) // self를 통째로 받아 소비한다
    }
}

fn main() {
    let mut r = Rectangle::new(3, 4); // self 없는 연관 함수는 타입 이름 ::으로 부른다
    println!("넓이: {}", r.area());
    r.widen(2);
    println!("{r:?}");
    println!("{r:#?}"); // 줄을 나눠 보기 좋게 출력
    let (w, h) = r.into_pair(); // 이 뒤로 r은 쓸 수 없다
    println!("{w} x {h}");
    let m = Meters(2.5);
    println!("{} m", m.0);
}
