use std::cell::Cell;

macro_rules! pair_once {
    // --8<-- [start:matcher]
    ($input:expr $(,)?) => {{
        // --8<-- [end:matcher]
        // --8<-- [start:binding]
        let saved = $input;
        (saved, saved)
        // --8<-- [end:binding]
    }};
}

fn main() {
    // --8<-- [start:verify]
    let calls = Cell::new(0);
    let saved = 5;
    let pair = pair_once!({
        calls.set(calls.get() + 1);
        saved + calls.get()
    },);
    assert_eq!(pair, (6, 6));
    assert_eq!(calls.get(), 1);
    assert_eq!(saved, 5);
    println!("pair: {pair:?}, caller: {saved}, calls: {}", calls.get());
    // --8<-- [end:verify]
}
