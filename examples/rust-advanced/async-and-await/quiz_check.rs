use std::cell::Cell;
use std::future::{Future, ready};
use std::pin::pin;
use std::task::{Context, Poll, Waker};

async fn work(input: u32, calls: &Cell<u32>) -> u32 {
    calls.set(calls.get() + 1);
    ready(input + 1).await
}

fn argument(calls: &Cell<u32>) -> u32 {
    calls.set(calls.get() + 1);
    8
}

fn main() {
    let args = Cell::new(0);
    let body = Cell::new(0);
    let unused = work(argument(&args), &body);
    assert_eq!((args.get(), body.get()), (1, 0));
    drop(unused);
    assert_eq!(body.get(), 0);

    let mut parent = pin!(async { work(8, &body).await * 2 });
    let mut cx = Context::from_waker(Waker::noop());
    assert_eq!(parent.as_mut().poll(&mut cx), Poll::Ready(18));
    assert_eq!(body.get(), 1);
    println!("lazy body and ready await verified");
}
