use std::mem::{align_of, offset_of, size_of};

#[repr(C)]
struct Entry {
    id: u16,
    kind: u8,
    ticks: u32,
}

fn main() {
    let entry = Entry {
        id: 7,
        kind: 2,
        ticks: 90,
    };
    assert_eq!((entry.id, entry.kind, entry.ticks), (7, 2, 90));

    // --8<-- [start:offsets]
    let kind = size_of::<u16>();
    let before_ticks = kind + size_of::<u8>();
    let ticks = before_ticks.div_ceil(align_of::<u32>()) * align_of::<u32>();
    assert_eq!(offset_of!(Entry, id), 0);
    assert_eq!(offset_of!(Entry, kind), kind);
    assert_eq!(offset_of!(Entry, ticks), ticks);
    // --8<-- [end:offsets]

    // --8<-- [start:tail]
    let alignment = align_of::<u16>()
        .max(align_of::<u8>())
        .max(align_of::<u32>());
    let end = ticks + size_of::<u32>();
    assert_eq!(align_of::<Entry>(), alignment);
    assert_eq!(size_of::<Entry>(), end.div_ceil(alignment) * alignment);
    // --8<-- [end:tail]

    // --8<-- [start:stride]
    let entries = [
        entry,
        Entry {
            id: 8,
            kind: 3,
            ticks: 100,
        },
    ];
    let start = std::ptr::from_ref(&entries[0]).addr();
    let next = std::ptr::from_ref(&entries[1]).addr();
    assert_eq!(next - start, size_of::<Entry>());
    println!("entry stride: ok");
    // --8<-- [end:stride]
}
