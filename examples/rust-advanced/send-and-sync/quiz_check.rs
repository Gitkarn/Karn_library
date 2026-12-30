use std::cell::RefCell;
use std::sync::{Arc, Mutex};

fn send<T: Send>() {}
fn sync<T: Sync>() {}

fn main() {
    // Q1: ownership can cross a thread boundary.
    send::<String>();
    // Q2: Sync permits a shared reference to cross the boundary.
    sync::<String>();
    send::<&String>();
    // Q3: an owned RefCell can be sent; the diagnostic examples check sharing.
    send::<RefCell<String>>();
    send::<&mut RefCell<String>>();
    // Q4: Arc<RefCell<u32>> fails in refcell_not_sync.rs.
    send::<Arc<u32>>();
    // Q5: Mutex makes access to a Send value mutually exclusive.
    send::<Arc<Mutex<RefCell<u32>>>>();
    sync::<Arc<Mutex<RefCell<u32>>>>();
    println!("Send and Sync quiz: ok");
}
