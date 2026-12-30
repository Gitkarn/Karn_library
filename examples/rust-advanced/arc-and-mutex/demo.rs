use std::sync::{Arc, Mutex};
use std::thread;

fn total() -> u32 {
    let count = Arc::new(Mutex::new(0));
    let worker_count = Arc::clone(&count);

    // --8<-- [start:worker]
    let worker = thread::spawn(move || {
        let mut guard = worker_count.lock().expect("count poisoned");
        *guard += 2;
    });
    // --8<-- [end:worker]

    // --8<-- [start:unlock]
    {
        let mut guard = count.lock().expect("count poisoned");
        *guard += 3;
    }
    worker.join().expect("worker panicked");
    // --8<-- [end:unlock]

    *count.lock().expect("count poisoned")
}

fn main() {
    println!("count={}", total());
}

#[test]
fn joins_after_unlocking() {
    for _ in 0..16 {
        assert_eq!(total(), 5);
    }
}
