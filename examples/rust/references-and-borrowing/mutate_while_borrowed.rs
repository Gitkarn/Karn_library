fn main() {
    let mut s = String::from("hello");
    let r = &s;
    s.push('!');
    println!("{r}");
}
