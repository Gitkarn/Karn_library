use std::cell::Cell;
use std::future::{Future, poll_fn};
use std::pin::pin;
use std::sync::Arc;
use std::sync::mpsc::{self, Sender, TryRecvError};
use std::task::{Context, Poll, Wake, Waker};

// --8<-- [start:notify]
struct Notify(Sender<()>);

impl Wake for Notify {
    fn wake(self: Arc<Self>) {
        let _ = self.0.send(());
    }
}
// --8<-- [end:notify]

fn main() {
    let (tx, rx) = mpsc::channel();
    let waker = Waker::from(Arc::new(Notify(tx)));
    let mut cx = Context::from_waker(&waker);

    // --8<-- [start:pending]
    let completed = Cell::new(false);
    let latest_waker = Cell::new(None);
    let mut task = pin!(poll_fn(|cx| {
        if completed.get() {
            Poll::Ready(21)
        } else {
            latest_waker.set(Some(cx.waker().clone()));
            Poll::Pending
        }
    }));
    assert_eq!(task.as_mut().poll(&mut cx), Poll::Pending);
    assert_eq!(rx.try_recv(), Err(TryRecvError::Empty));
    // --8<-- [end:pending]

    // --8<-- [start:finish]
    completed.set(true);
    latest_waker.take().expect("registered on Pending").wake();
    assert_eq!(rx.try_recv(), Ok(()));
    assert_eq!(task.as_mut().poll(&mut cx), Poll::Ready(21));
    println!("Pending -> wake -> Ready(21)");
    // --8<-- [end:finish]
}
