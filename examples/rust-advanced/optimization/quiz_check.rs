use std::hint::black_box;
use std::time::Instant;

#[path = "support/sum.rs"]
mod sum;

fn main() {
    // Q1: both implementations compute the same value.
    for input in [&[][..], &[0, 1, 2, 3], &[u32::MAX - 1, u32::MAX - 1]] {
        assert_eq!(sum::staged(input), sum::fused(input));
    }
    // Q2: the accumulation does not wrap at the u32 boundary.
    assert_eq!(sum::fused(&[u32::MAX - 1; 2]), 8_589_934_588);
    // Q3: black_box returns the value it receives.
    assert_eq!(black_box(42), 42);
    // Q4: measure with Instant and check the result, whatever the timing.
    let start = Instant::now();
    let total = black_box(sum::fused(black_box(&[2, 3, 4])));
    let _elapsed = start.elapsed();
    assert_eq!(total, 6);
    // Q5: the middle order statistic is the median for seven samples.
    let mut samples = [8, 2, 10, 500, 9, 1, 7];
    samples.sort_unstable();
    assert_eq!(samples[samples.len() / 2], 8);
    println!("optimization checks passed");
}
