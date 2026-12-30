use std::cell::Cell;

fn require_send<T: Send>() {}

fn main() {
    require_send::<&Cell<u32>>();
}
