use std::cell::RefCell;

fn main() {
    let note = RefCell::new(String::from("draft"));
    let read = note.borrow();
    assert!(note.try_borrow_mut().is_err());
    let length = read.len();
    drop(read);

    note.try_borrow_mut()
        .expect("read guard released")
        .push('!');
    println!("old length: {length}, new note: {}", note.borrow());
}
