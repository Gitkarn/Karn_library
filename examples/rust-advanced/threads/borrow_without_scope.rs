use std::thread;

fn main() {
    let message = String::from("hello");
    let worker = thread::spawn(|| message.len());
    let length = worker.join().expect("worker panicked");
    println!("length={length}");
}
