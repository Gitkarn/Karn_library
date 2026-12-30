use std::hint::black_box;
use std::time::Instant;

#[path = "support/sum.rs"]
mod sum;

// --8<-- [start:threshold]
fn with_threshold(values: &[u32], threshold: u32, calculate: fn(&[u32]) -> u64) -> u64 {
    let end = values.partition_point(|&value| value <= threshold);
    calculate(&values[..end])
}
// --8<-- [end:threshold]

// --8<-- [start:verify]
fn main() {
    let values = [0, 1, 2, 2, 3, 4, 5];
    for (threshold, expected) in [(0, 0), (2, 4), (3, 4), (5, 8)] {
        assert_eq!(with_threshold(&values, threshold, sum::staged), expected);
        assert_eq!(with_threshold(&values, threshold, sum::fused), expected);
        assert_eq!(with_threshold(&[], threshold, sum::fused), 0);
    }
    // --8<-- [end:verify]

    // --8<-- [start:timing]
    let mut samples = [0; 7];
    for time in &mut samples {
        let start = Instant::now();
        let total = black_box(with_threshold(black_box(&values), 4, sum::fused));
        *time = start.elapsed().as_nanos();
        assert_eq!(total, 8);
    }
    samples.sort_unstable();
    println!("sum=8 samples={}", samples.len());
    if std::env::args_os().any(|arg| arg == "--timings") {
        println!("median_ns={}", samples[samples.len() / 2]);
    }
}
// --8<-- [end:timing]
