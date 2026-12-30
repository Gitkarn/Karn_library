/// # Safety
///
/// ptr must be an aligned pointer to an initialized, readable u32,
/// and no conflicting access may occur during the read.
unsafe fn read_value(ptr: *const u32) -> u32 {
    *ptr
}

fn main() {
    let value = 4;
    // SAFETY: ptr comes from the shared borrow of a live initialized u32.
    assert_eq!(unsafe { read_value(&value) }, 4);
}
