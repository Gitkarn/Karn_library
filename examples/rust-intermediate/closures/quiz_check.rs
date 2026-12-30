fn from_shared<F: Fn() -> usize>(run: &F) -> usize {
    run()
}

fn from_mutable<F: FnMut() -> usize>(run: &mut F) -> usize {
    run()
}

fn from_owned<F: FnOnce() -> String>(run: F) -> String {
    run()
}

fn main() {
    let label = String::from("scan");
    let read = || label.len();
    assert_eq!(from_shared(&read), 4);
    assert_eq!(label, "scan");

    let mut minutes = 3;
    let mut update = || {
        minutes += 1;
        minutes
    };
    assert_eq!(from_mutable(&mut update), 4);
    assert_eq!(from_mutable(&mut update), 5);
    assert_eq!(minutes, 5);

    let read_owned = move || label.len();
    assert_eq!(from_shared(&read_owned), 4);
    assert_eq!(from_shared(&read_owned), 4);

    let mut minutes = vec![3];
    let mut append = move || {
        minutes.push(5);
        minutes.len()
    };
    assert_eq!(from_mutable(&mut append), 2);
    assert_eq!(from_mutable(&mut append), 3);

    let ticket = String::from("nightly");
    assert_eq!(from_owned(move || ticket), "nightly");
    println!("quiz=ok");
}
