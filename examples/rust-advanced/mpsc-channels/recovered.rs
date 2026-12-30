use std::sync::mpsc::{self, RecvTimeoutError};
use std::time::Duration;

fn main() {
    let (tx, rx) = mpsc::channel();
    tx.send(7).expect("receiver is alive");
    drop(tx);

    assert_eq!(rx.recv_timeout(Duration::ZERO), Ok(7));
    assert_eq!(
        rx.recv_timeout(Duration::ZERO),
        Err(RecvTimeoutError::Disconnected)
    );
    println!("received=7; disconnected");
}
