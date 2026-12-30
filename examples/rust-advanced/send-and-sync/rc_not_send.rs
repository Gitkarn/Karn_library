use std::rc::Rc;

fn main() {
    let count = Rc::new(7);
    let worker = std::thread::spawn(move || *count + 1);
    assert_eq!(worker.join().expect("worker finished"), 8);
}
