trait Output {
    fn line(&self) -> String;
}

struct Label(String);
struct Quantity(u32);

impl Output for Label {
    fn line(&self) -> String {
        self.0.to_owned()
    }
}

impl Output for Quantity {
    fn line(&self) -> String {
        self.0.to_string()
    }
}

fn line_of<T: Output>(item: &T) -> String {
    item.line()
}

fn main() {
    let label = Label(String::from("pickup"));
    let quantity = Quantity(8);
    let items: [&dyn Output; 2] = [&label, &quantity];

    assert_eq!(line_of(&label), items[0].line());
    assert_eq!(line_of(&quantity), items[1].line());
    assert_eq!(label.0, "pickup");
    println!("quiz=ok");
}
