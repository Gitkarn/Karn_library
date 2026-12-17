enum Light {
    Red,
    Yellow,
    Green,
}

fn name(light: &Light) -> &str {
    match light {
        Light::Red => "red",
        Light::Green => "green",
    }
}

fn main() {
    println!("{}", name(&Light::Red));
    println!("{}", name(&Light::Yellow));
    println!("{}", name(&Light::Green));
}
