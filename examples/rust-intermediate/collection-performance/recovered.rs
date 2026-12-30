use std::collections::HashMap;

fn main() {
    let rows = vec![(42, 3)];
    let map = HashMap::from([(42, 3)]);
    for key in [42, 7] {
        let from_rows = rows.iter().find(|&&(id, _)| id == key).map(|&(_, n)| n);
        let from_map = map.get(&key).copied();
        assert_eq!(from_rows, from_map);
        println!("key={key}: {from_rows:?}");
    }
}
