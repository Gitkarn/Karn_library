use std::future::{Future, poll_fn};
use std::pin::pin;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::task::{Context, Poll, Wake, Waker};

#[derive(Default)]
struct Counter(AtomicUsize);

impl Wake for Counter {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::Relaxed);
    }
}

fn main() {
    let counter = Arc::new(Counter::default());
    let waker = Waker::from(Arc::clone(&counter));
    let mut cx = Context::from_waker(&waker);
    let mut first = true;
    let mut task = pin!(poll_fn(|cx| {
        if std::mem::take(&mut first) {
            cx.waker().wake_by_ref();
            Poll::Pending
        } else {
            Poll::Ready(9)
        }
    }));
    assert_eq!(task.as_mut().poll(&mut cx), Poll::Pending);
    assert_eq!(counter.0.load(Ordering::Relaxed), 1);
    assert_eq!(task.as_mut().poll(&mut cx), Poll::Ready(9));
    println!("notification and result verified");
}
