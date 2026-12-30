use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::thread;

fn main() {
    let batches = [3, 5, 2];
    assert_eq!(batches.len(), 3);
    // --8<-- [start:count]
    let count = AtomicUsize::new(0);
    thread::scope(|scope| {
        for size in batches {
            let count = &count;
            scope.spawn(move || count.fetch_add(size, Ordering::Relaxed));
        }
    });
    let total = count.load(Ordering::Relaxed);
    assert_eq!(total, 10);
    // --8<-- [end:count]

    // --8<-- [start:publish]
    let report = AtomicUsize::new(0);
    let ready = AtomicBool::new(false);
    let publish = || {
        report.store(total * 2, Ordering::Relaxed);
        ready.store(true, Ordering::Release);
    };
    // --8<-- [end:publish]

    // --8<-- [start:read]
    thread::scope(|scope| {
        let writer = scope.spawn(publish);
        if ready.load(Ordering::Acquire) {
            assert_eq!(report.load(Ordering::Relaxed), 20);
        }
        writer.join().expect("publisher panicked");
    });
    assert!(ready.load(Ordering::Acquire));
    let report = report.load(Ordering::Relaxed);
    assert_eq!(report, 20);
    println!("total={total}, report={report}");
    // --8<-- [end:read]
}
