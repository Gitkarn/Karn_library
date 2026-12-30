trait Output {
    fn line(&self) -> String;
    fn tagged<T: std::fmt::Display>(&self, tag: T) -> String
    where
        Self: Sized,
    {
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
    let item: &dyn Output = &stock;
    println!("{}", item.line());
    println!("{}", stock.tagged(8));
}
