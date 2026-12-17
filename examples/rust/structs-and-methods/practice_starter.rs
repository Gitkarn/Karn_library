// 점수판 (뼈대): TODO 부분을 채우세요. 쓰지 않은 값의 경고는 아래 줄이 막는다.
#![allow(unused)]

struct Scoreboard {
    name: String,
    points: u32,
}

impl Scoreboard {
    fn new(name: &str) -> Self {
        // TODO 1: name을 String으로 바꿔 담고 points가 0인 Scoreboard를 돌려주세요.
        Scoreboard { name: String::new(), points: 0 }
    }

    fn add(&mut self, extra: u32) {
        // TODO 2: self.points에 extra를 더하세요.
    }

    fn summary(&self) -> String {
        // TODO 3: "Ann: 12" 같은 글자를 format!("{}: {}", ...)로 만들어 돌려주세요.
        String::new()
    }
}

fn main() {
    let mut board = Scoreboard::new("Ann");
    println!("{}", board.summary());
    board.add(5);
    board.add(7);
    println!("{}", board.summary());
    // 도전: struct 위에 #[derive(Debug)]를 쓰고 println!("{board:?}");를 불러 보세요.
}
