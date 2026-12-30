#[path = "support/ffi.rs"]
mod ffi;

fn main() {
    let bytes = vec![0, 5, 255];
    let stats = ffi::measure(&bytes).expect("valid slice");
    println!("total={} nonzero={}", stats.total, stats.nonzero);
    assert_eq!(bytes, [0, 5, 255]);
    assert_eq!(ffi::measure(&[]), Ok(ffi::ByteStats::default()));
}
