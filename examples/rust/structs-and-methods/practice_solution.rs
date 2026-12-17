#[derive(Debug)]
struct Scoreboard {
    name: String,
    points: u32,
}

impl Scoreboard {
    fn new(name: &str) -> Self {
        Scoreboard { name: String::from(name), points: 0 }
    }

    fn add(&mut self, extra: u32) {
        self.points += extra;
    }

    fn summary(&self) -> String {
        format!("{}: {}", self.name, self.points)
    }

    fn into_name(self) -> String {
        self.name // 필드를 밖으로 옮기려면 self를 소비한다
    }
}

fn main() {
    let mut board = Scoreboard::new("Ann");
    println!("{}", board.summary());
    board.add(5);
    board.add(7);
    println!("{}", board.summary());
    println!("{board:?}"); // 도전의 답
    let name = board.into_name(); // 이 뒤로 board는 쓸 수 없다
    println!("{name}");
}
