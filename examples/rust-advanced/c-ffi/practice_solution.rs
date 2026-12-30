// --8<-- [start:import]
#[path = "support/ffi.rs"]
mod ffi;
// --8<-- [end:import]

// --8<-- [start:filter]
fn mean_nonzero(bytes: &[u8]) -> Result<Option<f64>, ffi::MeasureError> {
    let stats = ffi::measure(bytes)?;
    if stats.nonzero == 0 {
        return Ok(None);
    }
    Ok(Some(stats.total as f64 / f64::from(stats.nonzero)))
}
// --8<-- [end:filter]

// --8<-- [start:verify]
fn main() {
    let readings = [0, 8, 12, 0];
    assert_eq!(mean_nonzero(&readings), Ok(Some(10.0)));
    assert_eq!(mean_nonzero(&[0, 0]), Ok(None));
    assert_eq!(mean_nonzero(&[]), Ok(None));
    println!("mean={:.1}", mean_nonzero(&readings).unwrap().unwrap());
}
// --8<-- [end:verify]
