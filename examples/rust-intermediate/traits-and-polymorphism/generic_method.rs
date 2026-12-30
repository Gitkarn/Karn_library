trait Output {
    fn line(&self) -> String;
    fn tagged<T: std::fmt::Display>(&self, tag: T) -> String {
        format!("{tag}: {}", self.line())
    }
}

struct Stock;

impl Output for Stock {
    fn line(&self) -> String {
        String::from("stock")
    }
}

fn main() {
    let stock = Stock;
    let _item: &dyn Output = &stock;
}
