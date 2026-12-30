use std::cell::RefCell;

fn main() {
    let cell = RefCell::new(2);
    let reading = cell.borrow();
    *cell.borrow_mut() += 1;
    println!("{}", *reading);
}
