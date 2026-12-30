use std::collections::HashMap;

// --8<-- [start:vec_count]
fn count_vec(keys: &[u32]) -> Vec<(u32, usize)> {
    let mut counts = Vec::<(u32, usize)>::new();
    for &key in keys {
        if let Some((_, count)) = counts.iter_mut().find(|(id, _)| *id == key) {
            *count += 1;
        } else {
            counts.push((key, 1));
        }
    }
    counts
}
// --8<-- [end:vec_count]

// --8<-- [start:map_count]
fn count_map(keys: &[u32]) -> HashMap<u32, usize> {
    let mut counts = HashMap::new();
    for &key in keys {
        *counts.entry(key).or_insert(0) += 1;
    }
    counts
}
// --8<-- [end:map_count]

fn main() {
    let keys = [42, 7, 42, 9, 7, 42];
    let counts = sorted_counts(&keys);
    assert_eq!(counts, [(7, 2), (9, 1), (42, 3)]);
    println!("records={} unique={}", keys.len(), counts.len());
    println!("{counts:?}");
}

// --8<-- [start:compare]
fn sorted_counts(keys: &[u32]) -> Vec<(u32, usize)> {
    let mut by_vec = count_vec(keys);
    let mut by_map: Vec<_> = count_map(keys).into_iter().collect();
    by_vec.sort_unstable_by_key(|&(key, _)| key);
    by_map.sort_unstable_by_key(|&(key, _)| key);
    assert_eq!(by_vec, by_map);
    by_vec
}
// --8<-- [end:compare]

#[cfg(test)]
mod tests {
    use super::sorted_counts;

    #[test]
    fn empty_input() {
        assert!(sorted_counts(&[]).is_empty());
    }

    #[test]
    fn repeated_and_distinct_keys() {
        assert_eq!(sorted_counts(&[42, 42, 42]), [(42, 3)]);
        assert_eq!(sorted_counts(&[3, 1, 2]), [(1, 1), (2, 1), (3, 1)]);
        assert_eq!(
            sorted_counts(&[42, 7, 42, 9, 7, 42]),
            [(7, 2), (9, 1), (42, 3)]
        );
    }
}
