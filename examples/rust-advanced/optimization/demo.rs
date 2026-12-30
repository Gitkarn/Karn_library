use std::hint::black_box;
use std::time::Instant;

#[path = "support/sum.rs"]
mod sum;

const SAMPLES: usize = 7;
type Sum = fn(&[u32]) -> u64;

// --8<-- [start:sample]
fn sample(f: Sum, values: &[u32], expected: u64) -> u128 {
    let start = Instant::now();
    let total = black_box(f(black_box(values)));
    let ns = start.elapsed().as_nanos();
    assert_eq!(total, expected);
    ns
}
// --8<-- [end:sample]

// --8<-- [start:rounds]
fn main() {
    let values: Vec<u32> = (0..100_000).map(|n| n % 100).collect();
    let expected = 2_450_000;
    let _ = sample(sum::staged, &values, expected);
    let _ = sample(sum::fused, &values, expected);
    let mut staged = [0; SAMPLES];
    let mut fused = [0; SAMPLES];

    for i in 0..SAMPLES {
        if i % 2 == 0 {
            staged[i] = sample(sum::staged, &values, expected);
            fused[i] = sample(sum::fused, &values, expected);
        } else {
            fused[i] = sample(sum::fused, &values, expected);
            staged[i] = sample(sum::staged, &values, expected);
        }
    }
    staged.sort_unstable();
    fused.sort_unstable();
    println!("sum={expected} samples={SAMPLES}");
    if std::env::args_os().any(|arg| arg == "--timings") {
        println!("staged_median_ns={}", staged[SAMPLES / 2]);
        println!("fused_median_ns={}", fused[SAMPLES / 2]);
    }
}
// --8<-- [end:rounds]
