use std::ptr;

fn swap_distinct<T>(items: &mut [T], a: usize, b: usize) -> bool {
    // --8<-- [start:checks]
    if a >= items.len() || b >= items.len() || a == b {
        return false;
    }
    // --8<-- [end:checks]

    // --8<-- [start:swap]
    let base = items.as_mut_ptr();
    // SAFETY: both offsets are in bounds, so the resulting pointers are
    // aligned and valid for reads and writes of one T. items supplies
    // exclusive access. Distinct indices give disjoint byte ranges,
    // including empty ranges for zero-sized elements.
    unsafe {
        ptr::swap_nonoverlapping(base.add(a), base.add(b), 1);
    }
    true
    // --8<-- [end:swap]
}

fn main() {
    // --8<-- [start:verify]
    let mut values = [3, 5, 7];
    assert!(swap_distinct(&mut values, 0, 2));
    assert_eq!(values, [7, 5, 3]);
    assert!(!swap_distinct(&mut values, 1, 1));
    assert_eq!(values, [7, 5, 3]);
    assert!(!swap_distinct(&mut values, 0, usize::MAX));
    assert_eq!(values, [7, 5, 3]);
    println!("swapped: {values:?}");
    // --8<-- [end:verify]
}
