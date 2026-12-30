use std::cell::{Cell, RefCell};
use std::sync::{Arc, Mutex};

// --8<-- [start:bounds]
fn require_send<T: Send>() {}
fn require_sync<T: Sync>() {}
// --8<-- [end:bounds]

fn main() {
    // --8<-- [start:references]
    require_send::<String>();
    require_sync::<String>();
    require_send::<&String>();
    require_send::<&mut Cell<u32>>();
    // --8<-- [end:references]

    // --8<-- [start:containers]
    require_send::<Cell<u32>>();
    require_send::<RefCell<u32>>();
    require_send::<Arc<Mutex<u32>>>();
    require_sync::<Arc<Mutex<u32>>>();
    // --8<-- [end:containers]
    println!("Send and Sync bounds: ok");
}
