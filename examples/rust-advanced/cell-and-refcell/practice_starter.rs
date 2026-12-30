use std::cell::{Cell, RefCell};

#[derive(Default)]
struct Journal {
    accepted: Cell<usize>,
    entries: RefCell<Vec<String>>,
}

impl Journal {
    fn append(&self, message: &str) -> bool {
        let _ = (&self.accepted, message);
        todo!("append and count only successful writes")
    }
}

fn main() {
    let journal = Journal::default();
    let reading = journal.entries.borrow();
    // TODO: 충돌에서 반환값과 성공 횟수를 확인한다.
    drop(reading);
    // TODO: 재시도하고 마지막 내용을 확인한다.
    let _ = Journal::append;
}
