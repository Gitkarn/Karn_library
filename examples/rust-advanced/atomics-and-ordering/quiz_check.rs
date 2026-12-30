use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};

fn main() {
    let count = AtomicUsize::new(0);
    assert_eq!(count.fetch_add(2, Ordering::Relaxed), 0);
    assert_eq!(count.fetch_add(3, Ordering::Relaxed), 2);
    assert_eq!(count.load(Ordering::Relaxed), 5);

    let ready = AtomicBool::new(false);
    assert!(!ready.load(Ordering::Acquire));
    ready.store(true, Ordering::Release);
    assert!(ready.load(Ordering::Acquire));

    let wrapping = AtomicUsize::new(usize::MAX);
    assert_eq!(wrapping.fetch_add(1, Ordering::Relaxed), usize::MAX);
    assert_eq!(wrapping.load(Ordering::Relaxed), 0);
    println!("atomic checks passed");
}
