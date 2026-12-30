use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    let original = Rc::new(RefCell::new(4));
    // Q1: clone adds a strong owner of the same value.
    let alias = Rc::clone(&original);
    assert!(Rc::ptr_eq(&original, &alias));
    assert_eq!(Rc::strong_count(&alias), 2);
    // Q2: moving the handle keeps the strong count unchanged.
    let moved = original;
    assert_eq!(Rc::strong_count(&moved), 2);
    // Q3: two read guards coexist.
    let reading = moved.borrow();
    let other_reading = alias.borrow();
    assert_eq!(*reading, *other_reading);
    // Q4: try_borrow_mut reports the overlap without a panic.
    assert!(alias.try_borrow_mut().is_err());
    // Q5: release both guards before retrying.
    drop((reading, other_reading));
    *alias.try_borrow_mut().expect("readers released") += 1;
    assert_eq!(*moved.borrow(), 5);
    println!("Rc and RefCell quiz: ok");
}
