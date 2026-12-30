use std::sync::mpsc::{self, RecvTimeoutError};
use std::time::Duration;

fn main() -> Result<(), RecvTimeoutError> {
    let (tx, rx) = mpsc::channel();
    tx.send(7).expect("receiver is alive");
    assert_eq!(rx.recv()?, 7);
    let next = rx.recv_timeout(Duration::ZERO);
    drop(tx);
    next.map(|_| ())
}
