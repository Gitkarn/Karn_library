use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::thread;

fn count() -> usize {
    // --8<-- [start:counter]
    let count = AtomicUsize::new(0);
    thread::scope(|scope| {
        for _ in 0..4 {
            scope.spawn(|| {
                for _ in 0..100 {
                    count.fetch_add(1, Ordering::Relaxed);
                }
            });
        }
    });
    count.load(Ordering::Relaxed)
    // --8<-- [end:counter]
}

fn published_value() -> usize {
    // --8<-- [start:publication]
    let data = AtomicUsize::new(0);
    let ready = AtomicBool::new(false);
    thread::scope(|scope| {
        let producer = scope.spawn(|| {
            data.store(42, Ordering::Relaxed);
            ready.store(true, Ordering::Release);
        });

        // A single probe can succeed before join. Otherwise fall back to join.
        if ready.load(Ordering::Acquire) {
            assert_eq!(data.load(Ordering::Relaxed), 42);
        }
        producer.join().expect("publisher panicked");
    });
    assert!(ready.load(Ordering::Acquire));
    data.load(Ordering::Relaxed)
    // --8<-- [end:publication]
}

fn main() {
    println!("count={}, published={}", count(), published_value());
}

#[test]
fn checks_counter_and_publication_repeatedly() {
    for _ in 0..16 {
        assert_eq!(count(), 400);
        assert_eq!(published_value(), 42);
    }
}
