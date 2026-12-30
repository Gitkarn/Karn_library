use std::cell::{Cell, RefCell};

fn main() {
    // Q1: Cell::get copies; changing the cell leaves the copy alone.
    let counter = Cell::new(3);
    let snapshot = counter.get();
    counter.set(5);
    assert_eq!((snapshot, counter.get()), (3, 5));

    // Q2: replace transfers ownership without a Copy requirement.
    let label = Cell::new(String::from("old"));
    assert_eq!(label.replace(String::from("new")), "old");
    assert_eq!(label.into_inner(), "new");

    // Q3: two read guards can coexist.
    let log = RefCell::new(vec![1]);
    let a = log.borrow();
    let b = log.try_borrow().expect("second reader");
    assert_eq!(*a, *b);
    // Q4: releasing a single guard does not allow a writer.
    drop(a);
    assert!(log.try_borrow_mut().is_err());
    drop(b);
    // Q5: a writer blocks reads until it is released.
    let mut writer = log.try_borrow_mut().expect("no readers");
    writer.push(2);
    assert!(log.try_borrow().is_err());
    drop(writer);
    assert_eq!(*log.borrow(), [1, 2]);
    println!("cell quiz: ok");
}
