use std::mem::{align_of, offset_of, size_of};

// --8<-- [start:types]
struct Native {
    tag: u8,
    count: u32,
    ready: u8,
}

#[repr(C)]
struct Header {
    tag: u8,
    count: u32,
    ready: u8,
}
// --8<-- [end:types]

fn round_up(bytes: usize, alignment: usize) -> usize {
    bytes.div_ceil(alignment) * alignment
}

fn main() {
    // --8<-- [start:native]
    let count = offset_of!(Native, count);
    assert_eq!(count % align_of::<u32>(), 0);
    assert_eq!(size_of::<Native>() % align_of::<Native>(), 0);
    let tags = [offset_of!(Native, tag), offset_of!(Native, ready)];
    assert_ne!(tags[0], tags[1]);
    assert!(
        tags.into_iter()
            .all(|tag| !(count..count + size_of::<u32>()).contains(&tag))
    );
    // --8<-- [end:native]

    // --8<-- [start:c_layout]
    let count = round_up(size_of::<u8>(), align_of::<u32>());
    let ready = count + size_of::<u32>();
    assert_eq!(offset_of!(Header, tag), 0);
    assert_eq!(offset_of!(Header, count), count);
    assert_eq!(offset_of!(Header, ready), ready);
    assert_eq!(
        align_of::<Header>(),
        align_of::<u32>().max(align_of::<u8>())
    );
    assert_eq!(
        size_of::<Header>(),
        round_up(ready + size_of::<u8>(), align_of::<Header>())
    );
    // --8<-- [end:c_layout]
    println!("layout invariants: ok");
}
