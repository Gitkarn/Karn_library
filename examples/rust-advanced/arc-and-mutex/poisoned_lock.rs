use std::sync::Mutex;
use std::thread;

fn main() -> Result<(), &'static str> {
    let count = Mutex::new(0);
    thread::scope(|scope| {
        let worker = scope.spawn(|| {
            let mut guard = count.lock().expect("initial lock");
            *guard = -1;
            std::panic::resume_unwind(Box::new("update interrupted"));
        });
        assert!(worker.join().is_err());
    });

    let _guard = count.lock().map_err(|_| "counter lock poisoned")?;
    Ok(())
}
