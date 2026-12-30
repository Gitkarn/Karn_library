use std::collections::HashMap;

fn main() {
    let mut rows = Vec::with_capacity(2);
    assert_eq!(rows.len(), 0);
    let start_capacity = rows.capacity();
    rows.push((42, 1));
    rows.push((7, 1));
    assert_eq!(rows.capacity(), start_capacity);
    assert_eq!(rows[0], (42, 1));
    assert_eq!(rows.iter().find(|&&(key, _)| key == 7), Some(&(7, 1)));

    let keys = [42, 7, 42];
    let mut counts = HashMap::with_capacity(2);
    for key in keys {
        *counts.entry(key).or_insert(0) += 1;
    }
    assert_eq!(keys.len(), 3);
    assert_eq!(counts.len(), 2);
    assert_eq!(counts.get(&42), Some(&2));
    assert!(counts.capacity() >= counts.len());
    println!("quiz=ok");
}
