// 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

#[derive(Clone, Copy)]
struct Dot {
    x: i32,
}

struct Counter {
    count: u32,
}

impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn widen(&mut self, extra: u32) {
        self.width += extra;
    }

    fn into_pair(self) -> (u32, u32) {
        (self.width, self.height)
    }
}

impl Dot {
    fn into_x(self) -> i32 {
        self.x
    }
}

impl Counter {
    fn bump(&mut self) {
        self.count += 1;
    }
}

fn add_bang(s: &mut String) {
    s.push('!');
}

fn main() {
    let mut text = String::from("hi");
    add_bang(&mut text); // Q1: text는 let mut이라 &mut를 만들 수 있다(let text였다면 E0596)
    assert_eq!(text, "hi!");
    let mut r = Rectangle { width: 3, height: 4 };
    assert_eq!(r.area(), 12);
    r.widen(2); // Q2: 필드를 고치는 메서드는 &mut self
    assert_eq!(r.area(), 20);
    assert_eq!(format!("{r:?}"), "Rectangle { width: 5, height: 4 }"); // Q5
    let mut c = Counter { count: 0 };
    c.bump();
    c.bump();
    assert_eq!(c.count, 2); // Q2: &mut self라면 u32 필드를 고칠 수 있다(&self면 E0594)
    let d = Dot { x: 7 };
    assert_eq!((d.into_x(), d.into_x()), (7, 7)); // Q3: Copy 타입은 self를 받아도 d가 남는다
    let pair = r.into_pair(); // Q3: Copy가 아닌 Rectangle은 이 줄로 r이 이동한다
    assert_eq!(pair, (5, 4));
    println!("quiz ok");
}
