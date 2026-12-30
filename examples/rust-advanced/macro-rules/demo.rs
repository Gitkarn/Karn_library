use std::cell::Cell;

// --8<-- [start:rules]
macro_rules! record_once {
    ($value:expr, $log:expr $(,)?) => {{
        let value = $value;
        $log.push(value);
        value
    }};
}
// --8<-- [end:rules]

fn next(calls: &Cell<u32>) -> u32 {
    let value = calls.get() + 1;
    calls.set(value);
    value
}

fn main() {
    // --8<-- [start:call]
    let calls = Cell::new(0);
    let value = 10;
    let mut log = Vec::new();
    let recorded = record_once!(value + next(&calls), log,);
    assert_eq!(calls.get(), 1);
    assert_eq!(log.as_slice(), &[11]);
    println!(
        "caller: {value}, result: {recorded}, calls: {}",
        calls.get()
    );
    // --8<-- [end:call]
}
