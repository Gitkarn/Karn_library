use std::sync::Mutex;
use std::thread;

fn main() {
    let count = Mutex::new(0);
    thread::scope(|scope| {
        let worker = scope.spawn(|| {
            let mut guard = count.lock().expect("initial lock");
            *guard = -1;
            std::panic::resume_unwind(Box::new("update interrupted"));
        });
        assert!(worker.join().is_err());
    });

    // --8<-- [start:repair]
    let mut guard = match count.lock() {
        Ok(guard) => guard,
        Err(poisoned) => {
            let mut guard = poisoned.into_inner();
            // This counter can be reset to a known good state.
            *guard = 0;
            count.clear_poison();
            guard
        }
    };
    *guard += 1;
    drop(guard);
    // --8<-- [end:repair]

    println!("recovered={}", *count.lock().expect("repaired count"));
}
