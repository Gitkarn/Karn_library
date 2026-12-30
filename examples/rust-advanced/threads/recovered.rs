use std::thread;

fn main() {
    let message = String::from("hello");
    let length = thread::scope(|scope| {
        scope
            .spawn(|| message.len())
            .join()
            .expect("worker panicked")
    });
    println!("{message}: {length}");
}
