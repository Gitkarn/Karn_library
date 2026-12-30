use std::mem::{align_of, offset_of, size_of};

struct Native(u8, u32);

#[repr(C)]
struct Pair(u8, u32);

fn main() {
    // Q1: alignment divides size, which includes any trailing padding.
    assert_eq!(size_of::<Pair>() % align_of::<Pair>(), 0);
    // Q2: the default layout constrains alignment and overlap, not order.
    let word = offset_of!(Native, 1);
    assert_eq!(word % align_of::<u32>(), 0);
    assert!(!(word..word + size_of::<u32>()).contains(&offset_of!(Native, 0)));
    // Q3: repr(C) places the second field at its next aligned offset.
    assert_eq!(offset_of!(Pair, 0), 0);
    let alignment = align_of::<u32>();
    assert_eq!(
        offset_of!(Pair, 1),
        size_of::<u8>().div_ceil(alignment) * alignment
    );
    // Q4: compute sizes from the current target, including pointer sizes.
    assert_eq!(size_of::<[usize; 2]>(), 2 * size_of::<usize>());
    // Q5: encode a wire format byte by byte, without reading padding.
    assert_eq!(0x1234_u16.to_be_bytes(), [0x12, 0x34]);
    println!("layout quiz: ok");
}
