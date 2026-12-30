use std::cell::Cell;

macro_rules! pair_twice {
    ($input:expr) => {
        ($input, $input)
    };
}

macro_rules! pair_once {
    ($input:expr $(,)?) => {{
        let saved = $input;
        (saved, saved)
    }};
}

fn main() {
    let calls = Cell::new(0);
    let saved = 10;
    let next = || {
        calls.set(calls.get() + 1);
        saved + calls.get()
    };
    assert_eq!(pair_twice!(next()), (11, 12));
    assert_eq!(calls.get(), 2);
    calls.set(0);
    assert_eq!(pair_once!(next(),), (11, 11));
    assert_eq!(calls.get(), 1);
    assert_eq!(saved, 10);
    println!("hygiene and evaluation counts verified");
}
