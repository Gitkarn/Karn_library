use std::cell::Cell;
use std::sync::{Arc, Mutex};

struct Draft {
    edits: Cell<u32>,
}

struct SharedDraft {
    edits: Arc<Mutex<u32>>,
}

fn main() {
    let draft = Draft {
        edits: Cell::new(2),
    };
    let shared = SharedDraft {
        edits: Arc::new(Mutex::new(2)),
    };
    // TODO: 바운드를 적용하고 두 타입의 상태를 각각 한 번 갱신한다.
    let _ = (draft.edits, shared.edits);
}
