use std::sync::mpsc;
use std::thread;

fn collect() -> Vec<(u32, &'static str)> {
    // --8<-- [start:send]
    let (tx, rx) = mpsc::channel();
    let first_tx = tx.clone();
    let first = thread::spawn(move || first_tx.send((1, "first")));
    let second_tx = tx.clone();
    let second = thread::spawn(move || second_tx.send((2, "second")));
    drop(tx);
    // --8<-- [end:send]

    // --8<-- [start:receive]
    let first = first.join();
    let second = second.join();
    first
        .expect("first worker panicked")
        .expect("receiver dropped");
    second
        .expect("second worker panicked")
        .expect("receiver dropped");
    let mut messages: Vec<_> = rx.into_iter().collect();
    messages.sort_unstable_by_key(|&(id, _)| id);
    // --8<-- [end:receive]
    messages
}

fn main() {
    for (id, message) in collect() {
        println!("{id}: {message}");
    }
}

#[test]
fn drains_after_senders_exit() {
    for _ in 0..16 {
        assert_eq!(collect(), [(1, "first"), (2, "second")]);
    }
}
