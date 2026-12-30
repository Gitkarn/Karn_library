// --8<-- [start:variants]
pub fn staged(values: &[u32]) -> u64 {
    let selected: Vec<_> = values.iter().copied().filter(|n| n % 2 == 0).collect();
    selected.into_iter().map(u64::from).sum()
}

pub fn fused(values: &[u32]) -> u64 {
    values
        .iter()
        .copied()
        .filter(|n| n % 2 == 0)
        .map(u64::from)
        .sum()
}
// --8<-- [end:variants]
