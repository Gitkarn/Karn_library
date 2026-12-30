struct Trace;

impl Drop for Trace {
    fn drop(&mut self) {
        println!("released");
    }
}

fn main() {
    let mut trace = Trace;
    trace.drop();
}
