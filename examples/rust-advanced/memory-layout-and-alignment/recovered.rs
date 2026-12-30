use std::mem::{align_of, size_of};

#[repr(align(4))]
struct Aligned(u8);

fn main() {
    assert_eq!(Aligned(7).0, 7);
    assert!(align_of::<Aligned>() >= 4);
    assert_eq!(size_of::<Aligned>() % align_of::<Aligned>(), 0);
    println!("alignment constraint: ok");
}
