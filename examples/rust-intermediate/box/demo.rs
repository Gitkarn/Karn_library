// --8<-- [start:list]
enum List {
    Empty,
    Node(i32, Box<List>),
}
// --8<-- [end:list]

impl List {
    fn prepend(self, value: i32) -> Self {
        Self::Node(value, Box::new(self))
    }
    // --8<-- [end:list]

    // --8<-- [start:count]
    fn len(&self) -> usize {
        let mut count = 0;
        let mut current = self;
        while let Self::Node(_, next) = current {
            count += 1;
            current = next.as_ref();
        }
        count
    }
    // --8<-- [end:count]

    fn first(&self) -> Option<i32> {
        match self {
            Self::Empty => None,
            Self::Node(value, _) => Some(*value),
        }
    }
}

fn main() {
    // --8<-- [start:ownership]
    let original = Box::new(42);
    let owner = original;
    let borrowed: &i32 = owner.as_ref();
    println!("빌린 값: {borrowed}, 소유한 값: {}", *owner);
    // --8<-- [end:ownership]

    let empty = List::Empty;
    let single = List::Empty.prepend(30);
    let list = List::Empty.prepend(30).prepend(20).prepend(10);

    println!("빈 리스트: {}", empty.len());
    println!("노드 하나: {}", single.len());
    println!("노드 여러 개: {}", list.len());
    println!("순회 후 첫 값: {:?}", list.first());
}

#[cfg(test)]
mod tests {
    use super::List;

    #[test]
    fn counts_empty_single_and_multiple_nodes() {
        assert_eq!(List::Empty.len(), 0);
        let single = List::Empty.prepend(30);
        assert_eq!(single.len(), 1);
        assert_eq!(single.prepend(20).prepend(10).len(), 3);
    }

    #[test]
    fn borrowed_count_preserves_the_list() {
        let list = List::Empty.prepend(20).prepend(10);
        assert_eq!(list.len(), 2);
        assert_eq!(list.len(), 2);
        assert_eq!(list.first(), Some(10));
        assert_eq!(List::Empty.first(), None);
    }
}
