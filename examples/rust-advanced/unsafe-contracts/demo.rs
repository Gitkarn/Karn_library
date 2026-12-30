use std::slice;

// --8<-- [start:contract]
/// `mid` 위치에서 슬라이스를 나눕니다. 범위 밖이면 `None`을 돌려줍니다.
fn split_checked<T>(items: &mut [T], mid: usize) -> Option<(&mut [T], &mut [T])> {
    let len = items.len();
    if mid > len {
        return None;
    }
    // --8<-- [end:contract]
    // --8<-- [start:boundary]
    let ptr = items.as_mut_ptr();
    // SAFETY: items supplies one live allocation for nonempty storage,
    // initialized elements, an aligned non-null pointer even for empty or
    // zero-sized slices, and a byte extent within isize::MAX.
    // mid <= len keeps ptr.add(mid) within the slice or one past its end.
    // The two ranges [0, mid) and [mid, len) partition the elements.
    // The returned mutable borrows are tied to the input borrow, and
    // this function does not access items through any other path.
    unsafe {
        let left = slice::from_raw_parts_mut(ptr, mid);
        let right = slice::from_raw_parts_mut(ptr.add(mid), len - mid);
        Some((left, right))
    }
    // --8<-- [end:boundary]
}

fn main() {
    let mut items = [10, 20, 30, 40];
    let (left, right) = split_checked(&mut items, 2).expect("valid midpoint");
    left[0] += 1;
    right[0] += 2;
    assert!(split_checked(&mut items, 5).is_none());
    println!("updated: {items:?}");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn edges_and_out_of_bounds() {
        let mut values = [1, 2];
        for mid in 0..=values.len() {
            assert_eq!(
                split_checked(&mut values, mid),
                Some([1, 2].split_at_mut(mid))
            );
        }
        assert!(split_checked(&mut values, usize::MAX).is_none());
    }

    #[test]
    fn empty_and_zero_sized_elements() {
        let mut empty: [u32; 0] = [];
        assert_eq!(
            split_checked(&mut empty, 0).map(|(a, b)| (a.len(), b.len())),
            Some((0, 0))
        );
        let mut units = [(); 3];
        assert_eq!(
            split_checked(&mut units, 1).map(|(a, b)| (a.len(), b.len())),
            Some((1, 2))
        );
    }
}
