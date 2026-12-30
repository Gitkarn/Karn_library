use std::cell::RefCell;

fn main() {
    let note = RefCell::new(String::from("draft"));
    let read = note.borrow();
    note.borrow_mut().push('!');
    println!("{}", read.as_str());
}
