struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn into_pair(self) -> (u32, u32) {
        (self.width, self.height)
    }
}

fn main() {
    let r = Rectangle { width: 3, height: 4 };
    let pair = r.into_pair();
    println!("{} {}", pair.0, r.width);
}
