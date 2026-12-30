use std::cell::Cell;

fn total(minutes: &[u32], minimum: u32) -> u32 {
    minutes.iter().filter(|&&value| value >= minimum).sum()
}

fn main() {
    let mut labels = vec![String::from("scan"), String::from("test")];
    let first: &String = labels.iter().next().unwrap();
    assert_eq!(first, "scan");
    let second: &mut String = labels.iter_mut().nth(1).unwrap();
    second.push('x');
    let mut owned = labels.into_iter();
    let first: String = owned.next().unwrap();
    assert_eq!(first, "scan");
    assert_eq!(owned.next().as_deref(), Some("testx"));

    let calls = Cell::new(0);
    let minutes = vec![4_u32, 6, 10];
    let pipeline = minutes.iter().filter(|&&value| value >= 6).map(|value| {
        calls.set(calls.get() + 1);
        *value
    });
    assert_eq!(calls.get(), 0);
    assert_eq!(pipeline.sum::<u32>(), 16);
    assert_eq!(calls.get(), 2);
    assert_eq!(minutes.len(), 3);

    assert_eq!(total(&[4, 6, 10], 6), 16);
    assert_eq!(total(&[4], 6), 0);
    assert_eq!(total(&[], 6), 0);
    println!("quiz=ok");
}
