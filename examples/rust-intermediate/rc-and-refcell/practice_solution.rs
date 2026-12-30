use std::cell::RefCell;
use std::rc::Rc;

type SharedLog = Rc<RefCell<Vec<&'static str>>>;

// --8<-- [start:append]
fn append(log: &SharedLog, message: &'static str) -> bool {
    match log.try_borrow_mut() {
        Ok(mut entries) => {
            entries.push(message);
            true
        }
        Err(_) => false,
    }
}
// --8<-- [end:append]

fn main() {
    // --8<-- [start:share]
    let first: SharedLog = Rc::new(RefCell::new(Vec::new()));
    let second = Rc::clone(&first);
    assert!(append(&first, "start"));
    assert!(append(&second, "finish"));
    println!("{:?}", first.borrow());
    // --8<-- [end:share]

    // --8<-- [start:retry]
    let reading = first.borrow();
    let added = append(&second, "retry");
    assert!(!added);
    assert_eq!(reading.as_slice(), ["start", "finish"]);
    println!("added while reading: {added}");
    drop(reading);
    assert!(append(&second, "retry"));
    assert_eq!(*first.borrow(), ["start", "finish", "retry"]);
    println!("{:?}", second.borrow());
    // --8<-- [end:retry]
}
