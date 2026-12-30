#[path = "support/ffi.rs"]
mod ffi;

fn main() {
    // Q1: a C symbol is linked and the C and Rust fields agree.
    assert_eq!(
        ffi::measure(&[3, 0]),
        Ok(ffi::ByteStats {
            total: 3,
            nonzero: 1
        })
    );
    // Q2: the input is borrowed and is still owned by Rust.
    let mut bytes = vec![255, 255];
    assert_eq!(ffi::measure(&bytes).unwrap().total, 510);
    bytes.push(1);
    assert_eq!(ffi::measure(&bytes).unwrap().total, 511);
    // Q3: zero length is valid.
    assert_eq!(ffi::measure(&[]), Ok(ffi::ByteStats::default()));
    // Q4: given at most u32::MAX bytes, the sum fits in u64.
    assert!(u64::from(u32::MAX).checked_mul(255).is_some());
    // Q5: initialized output and checked status yield an ordinary Rust value.
    let stats = ffi::measure(&[0, 4, 0]).unwrap();
    assert_eq!(stats.nonzero, 1);
    println!("ffi checks passed");
}
