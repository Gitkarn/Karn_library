use std::cell::RefCell;
use std::sync::Arc;

fn require_send<T: Send>() {}

fn main() {
    require_send::<Arc<RefCell<u32>>>();
}
