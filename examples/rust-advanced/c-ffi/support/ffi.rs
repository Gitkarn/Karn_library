use std::ffi::c_int;
use std::ptr;

// --8<-- [start:abi]
#[repr(C)]
#[derive(Debug, Default, PartialEq, Eq)]
pub struct ByteStats {
    pub total: u64,
    pub nonzero: u32,
}

unsafe extern "C" {
    fn measure_bytes(bytes: *const u8, length: usize, out: *mut ByteStats) -> c_int;
}
// --8<-- [end:abi]

#[derive(Debug, PartialEq, Eq)]
pub enum MeasureError {
    TooLong,
    ForeignStatus(c_int),
}

// --8<-- [start:wrapper]
pub fn measure(bytes: &[u8]) -> Result<ByteStats, MeasureError> {
    if u32::try_from(bytes.len()).is_err() {
        return Err(MeasureError::TooLong);
    }
    let input = if bytes.is_empty() {
        ptr::null()
    } else {
        bytes.as_ptr()
    };
    let mut result = ByteStats::default();
    // SAFETY: input points to bytes.len() readable bytes (or NULL for zero).
    // result is a separate aligned writable C-layout struct. C retains neither
    // pointer, does not modify input and does not unwind into Rust.
    let status = unsafe { measure_bytes(input, bytes.len(), &mut result) };
    if status == 0 {
        Ok(result)
    } else {
        Err(MeasureError::ForeignStatus(status))
    }
}
// --8<-- [end:wrapper]

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn c_rejects_null_nonempty_without_writing() {
        let mut result = ByteStats {
            total: 17,
            nonzero: 2,
        };
        // SAFETY: the C contract rejects this exact NULL/positive length pair
        // before reading input, and result is separately writable.
        let status = unsafe { measure_bytes(ptr::null(), 1, &mut result) };
        assert_eq!(status, 1);
        assert_eq!(
            result,
            ByteStats {
                total: 17,
                nonzero: 2
            }
        );
    }
}
