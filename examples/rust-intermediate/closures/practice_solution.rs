fn twice<F: FnMut() -> T, T>(mut run: F) -> (T, T) {
    (run(), run())
}

fn once<F: FnOnce() -> T, T>(run: F) -> T {
    run()
}

fn main() {
    // --8<-- [start:read]
    let label = String::from("deploy");
    let read = || label.len();
    println!("lengths: {:?}", twice(read));
    println!("label: {label}");
    // --8<-- [end:read]

    // --8<-- [start:update]
    let mut minutes = 2;
    let update = || {
        minutes += 2;
        minutes
    };
    println!("minutes: {:?}", twice(update));
    // --8<-- [end:update]

    // --8<-- [start:finish]
    let ticket = String::from("nightly");
    let finish = move || ticket;
    println!("ticket: {}", once(finish));
    // --8<-- [end:finish]
}
