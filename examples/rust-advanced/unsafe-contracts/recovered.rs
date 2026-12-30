/// # Safety
///
/// ptr must be an aligned pointer to an initialized, readable u32,
/// and no conflicting access may occur during the read.
unsafe fn read_value(ptr: *const u32) -> u32 {
    // SAFETY: the caller guarantees the pointer and access conditions.
    unsafe { *ptr }
}

fn main() {
    let value = 4;
    // SAFETY: ptr comes from the shared borrow of a live initialized u32.
    let read = unsafe { read_value(&value) };
    assert_eq!(read, value);
    println!("read: {read}");
}
