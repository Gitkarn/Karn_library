use std::thread;

fn calculate() -> (usize, i32) {
    // --8<-- [start:spawn]
    let title = String::from("Rust");
    let owned = thread::spawn(move || title.len());
    // --8<-- [end:spawn]

    // --8<-- [start:scope]
    let values = vec![2, 4, 6];
    let scoped = thread::scope(|scope| {
        let sum = scope.spawn(|| values.iter().sum::<i32>());
        sum.join().expect("sum worker panicked")
    });
    assert_eq!(values.len(), 3);
    // --8<-- [end:scope]

    (owned.join().expect("title worker panicked"), scoped)
}

fn main() {
    let (length, sum) = calculate();
    println!("length={length}, sum={sum}");
}

#[test]
fn keeps_results_across_runs() {
    for _ in 0..16 {
        assert_eq!(calculate(), (4, 12));
    }
}
