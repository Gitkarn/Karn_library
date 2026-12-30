use std::thread;

fn main() {
    let owned = String::from("job");
    assert_eq!(thread::spawn(move || owned).join().unwrap(), "job");

    let mut value = 4;
    thread::scope(|scope| {
        scope.spawn(|| value += 1);
    });
    assert_eq!(value, 5);

    let worker = thread::spawn(|| std::panic::resume_unwind(Box::new("job failed")));
    let error = worker.join().unwrap_err();
    assert_eq!(error.downcast_ref::<&str>(), Some(&"job failed"));
    println!("thread checks passed");
}
