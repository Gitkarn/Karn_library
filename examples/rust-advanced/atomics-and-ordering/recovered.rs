use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::thread;

fn main() {
    let ready = AtomicBool::new(false);
    let payload = AtomicUsize::new(0);
    thread::scope(|scope| {
        let writer = scope.spawn(|| {
            payload.store(7, Ordering::Relaxed);
            ready.store(true, Ordering::Release);
        });
        if ready.load(Ordering::Acquire) {
            assert_eq!(payload.load(Ordering::Relaxed), 7);
        }
        writer.join().expect("publisher panicked");
    });

    assert!(ready.load(Ordering::Acquire));
    println!("payload={}", payload.load(Ordering::Relaxed));
}
