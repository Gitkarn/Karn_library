use std::cell::Cell;
use std::sync::{Arc, Mutex};

struct Draft {
    edits: Cell<u32>,
}

struct SharedDraft {
    edits: Arc<Mutex<u32>>,
}

// --8<-- [start:assertions]
fn require_send<T: Send>() {}
fn require_sync<T: Sync>() {}

fn check_bounds() {
    require_send::<Draft>();
    require_send::<SharedDraft>();
    require_sync::<SharedDraft>();
}
// --8<-- [end:assertions]

fn main() {
    check_bounds();
    let draft = Draft {
        edits: Cell::new(2),
    };
    let shared = SharedDraft {
        edits: Arc::new(Mutex::new(2)),
    };

    // --8<-- [start:transfer]
    let owned = std::thread::spawn(move || {
        let draft = draft;
        draft.edits.set(draft.edits.get() + 1);
        draft.edits.get()
    });
    assert_eq!(owned.join().expect("owned draft worker finished"), 3);
    // --8<-- [end:transfer]

    // --8<-- [start:update]
    let other = Arc::clone(&shared.edits);
    let worker = std::thread::spawn(move || {
        *other.lock().expect("worker lock") += 1;
    });
    worker.join().expect("shared draft worker finished");
    let edits = *shared.edits.lock().expect("main lock");
    assert_eq!(edits, 3);
    println!("shared draft edits: {edits}");
    // --8<-- [end:update]
}
