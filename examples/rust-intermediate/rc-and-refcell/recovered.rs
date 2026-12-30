use std::cell::RefCell;

fn main() {
    let cell = RefCell::new(2);
    let reading = cell.borrow();
    assert!(cell.try_borrow_mut().is_err());
    let before = *reading;
    drop(reading);

    *cell.try_borrow_mut().expect("reader released") += 1;
    println!("{before} -> {}", cell.borrow());
}
