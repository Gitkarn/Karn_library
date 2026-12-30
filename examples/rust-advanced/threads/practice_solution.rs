use std::thread;

fn main() {
    let label = String::from("batch");
    let readings = [3, 7, 8, 2];
    assert_eq!(label.len(), 5);
    assert_eq!(readings.len(), 4);
    // --8<-- [start:owned]
    let label_job = thread::spawn(move || label.to_uppercase());
    // --8<-- [end:owned]

    // --8<-- [start:borrowed]
    let (left_total, right_total) = thread::scope(|scope| {
        let (left, right) = readings.split_at(2);
        let first = scope.spawn(|| left.iter().sum::<i32>());
        let second = scope.spawn(|| right.iter().sum::<i32>());
        let first = first.join();
        let second = second.join();
        (
            first.expect("left worker panicked"),
            second.expect("right worker panicked"),
        )
    });
    // --8<-- [end:borrowed]

    // --8<-- [start:output]
    let label = label_job.join().expect("label worker panicked");
    assert_eq!((left_total, right_total), (10, 10));
    println!(
        "{label}: {} readings, total={}",
        readings.len(),
        left_total + right_total
    );
    // --8<-- [end:output]
}
