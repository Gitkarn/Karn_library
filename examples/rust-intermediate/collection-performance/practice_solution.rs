use std::collections::HashMap;
use std::hint::black_box;
use std::time::{Duration, Instant};

// --8<-- [start:input]
fn make_input(n: u32, k: u32) -> Vec<u32> {
    assert!(k > 0 && k <= n);
    (0..n).map(|i| i % k).collect()
}
// --8<-- [end:input]

// --8<-- [start:aggregate]
fn count_vec(keys: &[u32], initial_capacity: usize) -> Vec<(u32, usize)> {
    let mut counts = Vec::<(u32, usize)>::with_capacity(initial_capacity);
    for &key in keys {
        if let Some((_, count)) = counts.iter_mut().find(|(id, _)| *id == key) {
            *count += 1;
        } else {
            counts.push((key, 1));
        }
    }
    counts
}

fn count_map(keys: &[u32], initial_capacity: usize) -> HashMap<u32, usize> {
    let mut counts = HashMap::with_capacity(initial_capacity);
    for &key in keys {
        *counts.entry(key).or_insert(0) += 1;
    }
    counts
}

fn verify(keys: &[u32], k: usize, initial_capacity: usize) -> (usize, usize) {
    let mut rows = count_vec(keys, initial_capacity);
    let counts = count_map(keys, initial_capacity);
    assert_eq!(rows.len(), k);
    let capacities = (rows.capacity(), counts.capacity());
    assert!(capacities.0 >= k && capacities.1 >= k);

    let mut pairs: Vec<_> = counts.into_iter().collect();
    rows.sort_unstable_by_key(|&(key, _)| key);
    pairs.sort_unstable_by_key(|&(key, _)| key);
    assert_eq!(rows, pairs);
    assert_eq!(
        rows.iter().map(|&(_, count)| count).sum::<usize>(),
        keys.len()
    );
    capacities
}
// --8<-- [end:aggregate]

// --8<-- [start:measure]
fn measure<T>(aggregate: impl FnOnce() -> T) -> Duration {
    let start = Instant::now();
    let counts = black_box(aggregate());
    let elapsed = start.elapsed();
    drop(counts);
    elapsed
}

fn median(mut times: [Duration; 9]) -> Duration {
    times.sort_unstable();
    times[times.len() / 2]
}

fn benchmark(keys: &[u32], initial_capacity: usize) -> (Duration, Duration) {
    let vec_time = || measure(|| count_vec(black_box(keys), initial_capacity));
    let map_time = || measure(|| count_map(black_box(keys), initial_capacity));
    // 한 번씩 예열한 뒤, 매 회차에서 먼저 실행할 쪽을 바꿉니다.
    vec_time();
    map_time();
    let mut vec_times = [Duration::ZERO; 9];
    let mut map_times = [Duration::ZERO; 9];
    for round in 0..vec_times.len() {
        let (vec_sample, map_sample) = if round % 2 == 0 {
            (vec_time(), map_time())
        } else {
            let map_sample = map_time();
            (vec_time(), map_sample)
        };
        vec_times[round] = vec_sample;
        map_times[round] = map_sample;
    }
    (median(vec_times), median(map_times))
}
// --8<-- [end:measure]

fn main() {
    let measure_time = std::env::args().any(|arg| arg == "--measure");
    for (n, k) in [(4_000, 16), (16_000, 16), (16_000, 512)] {
        let keys = make_input(n, k);
        let unique = k as usize;
        for initial_capacity in [0, unique] {
            let (vec_capacity, map_capacity) = verify(&keys, unique, initial_capacity);
            if measure_time {
                let (by_vec, by_map) = benchmark(&keys, initial_capacity);
                println!(
                    "n={n} k={k} reserve={initial_capacity} \
                     vec(cap={vec_capacity})={by_vec:?} map(cap={map_capacity})={by_map:?}"
                );
            }
        }
        println!("n={n} k={k}: equal");
    }
}
