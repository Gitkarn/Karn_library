struct Trace;

impl Drop for Trace {
    fn drop(&mut self) {
        println!("released");
    }
}

fn main() {
    let trace = Trace;
    drop(trace);
    println!("next operation");
}
