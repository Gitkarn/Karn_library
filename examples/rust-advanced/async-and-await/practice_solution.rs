use std::cell::Cell;
use std::future::Future;
use std::pin::pin;
use std::task::{Context, Poll, Waker};

// --8<-- [start:line]
async fn line_total(price: u32, units: u32, calls: &Cell<u32>) -> u32 {
    calls.set(calls.get() + 1);
    price * units
}
// --8<-- [end:line]

fn main() {
    // --8<-- [start:build]
    let calls = Cell::new(0);
    let mut cart = pin!(async {
        let pencils = line_total(4, 3, &calls).await;
        let notebook = line_total(9, 2, &calls).await;
        pencils + notebook
    });
    assert_eq!(calls.get(), 0);
    // --8<-- [end:build]

    // --8<-- [start:poll]
    let mut cx = Context::from_waker(Waker::noop());
    assert_eq!(cart.as_mut().poll(&mut cx), Poll::Ready(30));
    assert_eq!(calls.get(), 2);
    println!("before: 0, after: {}, total: 30", calls.get());
    // --8<-- [end:poll]
}
