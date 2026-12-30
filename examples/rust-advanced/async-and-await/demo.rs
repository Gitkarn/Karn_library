use std::cell::Cell;
use std::future::Future;
use std::pin::pin;
use std::task::{Context, Poll, Waker};

// --8<-- [start:body]
async fn subtotal(units: u32, polled: &Cell<u32>) -> u32 {
    polled.set(polled.get() + 1);
    units * 10
}

async fn invoice(units: u32, polled: &Cell<u32>) -> u32 {
    subtotal(units, polled).await + 5
}
// --8<-- [end:body]

fn main() {
    let polled = Cell::new(0);
    // --8<-- [start:lazy]
    let unused = invoice(100, &polled);
    drop(unused);
    let mut task = pin!(invoice(3, &polled));
    println!("before poll: {}", polled.get());
    // --8<-- [end:lazy]

    let mut cx = Context::from_waker(Waker::noop());
    let Poll::Ready(total) = task.as_mut().poll(&mut cx) else {
        panic!("this invoice has no source of Pending");
    };
    println!("after poll: {}, total: {total}", polled.get());
}
