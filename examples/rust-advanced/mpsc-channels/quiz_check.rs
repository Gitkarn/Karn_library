use std::sync::mpsc::{self, TryRecvError};

fn main() {
    let (tx, rx) = mpsc::channel();
    let extra = tx.clone();
    assert_eq!(rx.try_recv(), Err(TryRecvError::Empty));
    tx.send(1).unwrap();
    tx.send(2).unwrap();
    drop(tx);
    assert_eq!(rx.try_recv(), Ok(1));
    assert_eq!(rx.try_recv(), Ok(2));
    assert_eq!(rx.try_recv(), Err(TryRecvError::Empty));
    drop(extra);
    assert_eq!(rx.try_recv(), Err(TryRecvError::Disconnected));
    drop(rx);

    let (tx, rx) = mpsc::channel();
    drop(rx);
    assert_eq!(tx.send(3).unwrap_err().0, 3);
    println!("channel checks passed");
}
