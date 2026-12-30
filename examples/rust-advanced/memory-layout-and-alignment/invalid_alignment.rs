#[repr(align(3))]
struct Aligned(u8);

fn main() {
    assert_eq!(Aligned(7).0, 7);
}
