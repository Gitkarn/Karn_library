use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let batches = [[2, 4], [1, 5]];
    assert_eq!(batches.len(), 2);
    // --8<-- [start:state]
    let total = Arc::new(Mutex::new(0));
    let mut workers = Vec::new();
    // --8<-- [end:state]

    // --8<-- [start:workers]
    for batch in batches {
        let total = Arc::clone(&total);
        workers.push(thread::spawn(move || {
            let subtotal: i32 = batch.iter().sum();
            let mut guard = total.lock().expect("total poisoned");
            *guard += subtotal;
        }));
    }
    // --8<-- [end:workers]

    // --8<-- [start:finish]
    for worker in workers {
        worker.join().expect("worker panicked");
    }
    let result = *total.lock().expect("total poisoned");
    assert_eq!(result, 12);
    println!("total={result}");
    // --8<-- [end:finish]
}
