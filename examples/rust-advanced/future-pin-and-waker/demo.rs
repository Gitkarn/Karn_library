use std::future::Future;
use std::pin::{Pin, pin};
use std::sync::Arc;
use std::sync::mpsc::{self, SyncSender};
use std::task::{Context, Poll, Wake, Waker};

// --8<-- [start:wake]
struct Notify(SyncSender<()>);

impl Wake for Notify {
    fn wake(self: Arc<Self>) {
        self.wake_by_ref();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        // A full queue already holds a notification. A closed queue means
        // the executor has returned.
        let _ = self.0.try_send(());
    }
}
// --8<-- [end:wake]

// --8<-- [start:executor]
fn block_on<F: Future>(task: F) -> F::Output {
    let (tx, rx) = mpsc::sync_channel(1);
    let wake = Waker::from(Arc::new(Notify(tx)));
    let mut cx = Context::from_waker(&wake);
    let mut task = pin!(task);

    loop {
        match task.as_mut().poll(&mut cx) {
            Poll::Ready(value) => return value,
            Poll::Pending => rx.recv().expect("executor still owns its waker"),
        }
    }
}
// --8<-- [end:executor]

// --8<-- [start:yield]
#[derive(Default)]
struct YieldOnce {
    pending_returned: bool,
}

impl Future for YieldOnce {
    type Output = ();

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<()> {
        if self.pending_returned {
            return Poll::Ready(());
        }
        self.pending_returned = true;
        cx.waker().wake_by_ref();
        Poll::Pending
    }
}
// --8<-- [end:yield]

fn main() {
    let result = block_on(async {
        println!("before await");
        YieldOnce::default().await;
        println!("after wake and repoll");
        42
    });
    println!("ready: {result}");
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::cell::Cell;
    use std::future::poll_fn;
    use std::sync::atomic::{AtomicBool, Ordering};
    use std::thread;

    #[test]
    fn early_and_repeated_wakes_are_coalesced_and_ready_ends_polling() {
        let polls = Cell::new(0);
        let result = block_on(poll_fn(|cx| {
            polls.set(polls.get() + 1);
            match polls.get() {
                1 => {
                    cx.waker().wake_by_ref();
                    cx.waker().wake_by_ref();
                    Poll::Pending
                }
                2 => {
                    cx.waker().wake_by_ref();
                    Poll::Ready(42)
                }
                _ => panic!("polled after Ready"),
            }
        }));
        assert_eq!((polls.get(), result), (2, 42));
    }

    #[test]
    fn external_wake_after_pending_schedules_another_poll() {
        let (tx, rx) = mpsc::sync_channel(1);
        let waker = Waker::from(Arc::new(Notify(tx)));
        let mut cx = Context::from_waker(&waker);
        let event_waker = Cell::new(None);
        let completed = Arc::new(AtomicBool::new(false));
        let mut task = pin!(poll_fn(|cx| {
            if completed.load(Ordering::Acquire) {
                Poll::Ready(7)
            } else {
                event_waker.set(Some(cx.waker().clone()));
                Poll::Pending
            }
        }));

        assert_eq!(task.as_mut().poll(&mut cx), Poll::Pending);
        assert_eq!(rx.try_recv(), Err(mpsc::TryRecvError::Empty));
        // Drive the event source only after the first poll returns.
        let event = event_waker.take().expect("first poll registered a waker");
        let worker_completed = Arc::clone(&completed);
        thread::spawn(move || {
            worker_completed.store(true, Ordering::Release);
            event.wake();
        })
        .join()
        .unwrap();
        rx.recv().unwrap();
        assert_eq!(task.as_mut().poll(&mut cx), Poll::Ready(7));
    }
}
