struct Trace(&'static str);

impl Drop for Trace {
    fn drop(&mut self) {
        println!("{}", self.0);
    }
}

// --8<-- [start:fields]
struct Frame {
    first: Trace,
    second: Trace,
}

impl Drop for Frame {
    fn drop(&mut self) {
        println!("frame: {} then {}", self.first.0, self.second.0);
    }
}
// --8<-- [end:fields]

fn main() {
    // --8<-- [start:scope]
    let _outer = Trace("outer");
    {
        let _early = Trace("early");
        let _frame = Frame {
            first: Trace("first"),
            second: Trace("second"),
        };
    }
    // --8<-- [end:scope]

    // --8<-- [start:early]
    let original = Trace("moved");
    let owner = original;
    println!("after move");
    drop(owner);
    println!("after explicit release");
    // --8<-- [end:early]
}
