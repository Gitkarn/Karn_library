use std::cell::{Cell, RefCell};

fn main() {
    // --8<-- [start:copy]
    let counter = Cell::new(0_u32);
    let shared_counter = &counter;
    shared_counter.set(shared_counter.get() + 1);
    println!("count: {}", counter.get());
    // --8<-- [end:copy]

    // --8<-- [start:replace]
    let title = Cell::new(String::from("draft"));
    let previous = title.replace(String::from("ready"));
    println!("previous: {previous}");
    println!("current: {}", title.take());
    assert_eq!(title.into_inner(), String::new());
    // --8<-- [end:replace]

    // --8<-- [start:guards]
    let items = RefCell::new(vec!["start"]);
    {
        let read = items.borrow();
        let other = items.try_borrow().expect("shared reads");
        assert_eq!(*read, *other);
        assert!(items.try_borrow_mut().is_err());
    }
    {
        let mut write = items.try_borrow_mut().expect("read scope ended");
        assert!(items.try_borrow().is_err());
        write.push("finish");
    }
    println!("items: {}", items.borrow().join(", "));
    // --8<-- [end:guards]
}
