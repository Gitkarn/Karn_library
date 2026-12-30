fn replace_at(items: &mut [u32], index: usize, replacement: u32) -> Option<u32> {
    let slot = items.get_mut(index)?;
    Some(std::mem::replace(slot, replacement))
}

fn main() {
    let mut data = [10, 20];
    assert_eq!(replace_at(&mut data, 1, 30), Some(20));
    assert_eq!(data, [10, 30]);
    assert_eq!(replace_at(&mut data, 2, 99), None);
    assert_eq!(data, [10, 30]);
    assert_eq!(replace_at(&mut [], 0, 99), None);
    println!("safe bounds and mutation verified");
}
