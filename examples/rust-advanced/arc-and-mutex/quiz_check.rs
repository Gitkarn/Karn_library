use std::sync::{Arc, Mutex, TryLockError};

fn main() {
    let state = Arc::new(Mutex::new(1));
    let shared = Arc::clone(&state);
    assert!(Arc::ptr_eq(&state, &shared));
    let guard = state.lock().unwrap();
    assert!(matches!(shared.try_lock(), Err(TryLockError::WouldBlock)));
    drop(guard);
    *shared.try_lock().unwrap() += 1;
    assert_eq!(*state.lock().unwrap(), 2);
    println!("mutex checks passed");
}
