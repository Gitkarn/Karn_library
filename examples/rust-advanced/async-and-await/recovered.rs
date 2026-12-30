use std::future::{Future, ready};
use std::pin::pin;
use std::task::{Context, Poll, Waker};

fn main() {
    let mut calculation = pin!(async { ready(35).await });
    let mut cx = Context::from_waker(Waker::noop());
    assert_eq!(calculation.as_mut().poll(&mut cx), Poll::Ready(35));
    println!("amount: 35");
}
