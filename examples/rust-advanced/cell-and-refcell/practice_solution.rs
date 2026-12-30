use std::cell::{Cell, RefCell};

#[derive(Default)]
struct Journal {
    accepted: Cell<usize>,
    entries: RefCell<Vec<String>>,
}

impl Journal {
    // --8<-- [start:append]
    fn append(&self, message: &str) -> bool {
        let Ok(mut entries) = self.entries.try_borrow_mut() else {
            return false;
        };
        entries.push(message.to_owned());
        self.accepted.set(entries.len());
        true
    }
    // --8<-- [end:append]
}

fn main() {
    let journal = Journal::default();
    let reading = journal.entries.borrow();
    // --8<-- [start:conflict]
    assert!(!journal.append("start"));
    assert_eq!(journal.accepted.get(), 0);
    assert!(reading.is_empty());
    drop(reading);
    // --8<-- [end:conflict]

    // --8<-- [start:retry]
    assert!(journal.append("start"));
    assert!(journal.append("finish"));
    assert_eq!(journal.accepted.get(), 2);
    assert_eq!(*journal.entries.borrow(), ["start", "finish"]);
    println!("accepted: {}", journal.accepted.get());
    // --8<-- [end:retry]
}
