use std::sync::mpsc;
use std::thread;

fn main() {
    let batches = [(2, vec![4, 6]), (1, vec![1, 2])];
    assert_eq!(batches.len(), 2);
    // --8<-- [start:send]
    let (tx, rx) = mpsc::channel();
    let mut workers = Vec::new();
    for (id, batch) in batches {
        let tx = tx.clone();
        workers.push(thread::spawn(move || {
            let sum = batch.into_iter().sum::<i32>();
            tx.send((id, sum))
        }));
    }
    // --8<-- [end:send]

    // --8<-- [start:close]
    drop(tx);
    for worker in workers {
        worker
            .join()
            .expect("worker panicked")
            .expect("receiver dropped");
    }
    // --8<-- [end:close]

    // --8<-- [start:collect]
    let mut sums: Vec<_> = rx.into_iter().collect();
    sums.sort_unstable_by_key(|&(id, _)| id);
    assert_eq!(sums, [(1, 3), (2, 10)]);
    for (id, sum) in sums {
        println!("{id}: {sum}");
    }
    // --8<-- [end:collect]
}
