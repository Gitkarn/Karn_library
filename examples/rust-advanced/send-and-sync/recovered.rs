use std::cell::Cell;
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let cell = Cell::new(7);
    let owned = thread::spawn(move || {
        cell.set(cell.get() + 1);
        cell.get()
    });
    println!("owned result: {}", owned.join().expect("worker finished"));

    let count = Arc::new(Mutex::new(7));
    let worker_count = Arc::clone(&count);
    let worker = thread::spawn(move || {
        *worker_count.lock().expect("worker acquires lock") += 1;
    });
    worker.join().expect("worker finished");
    println!(
        "shared result: {}",
        *count.lock().expect("main acquires lock")
    );
}
