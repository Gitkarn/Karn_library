fn add_bang(s: &String) {
    s.push('!');
}

fn main() {
    let s = String::from("hello");
    add_bang(&s);
    println!("{s}");
}
