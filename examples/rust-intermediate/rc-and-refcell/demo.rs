use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    // --8<-- [start:owners]
    let first = Rc::new(RefCell::new(2));
    let second = Rc::clone(&first);
    println!("owners: {}", Rc::strong_count(&first));
    // --8<-- [end:owners]

    // --8<-- [start:mutation]
    *second.borrow_mut() += 3;
    println!("shared value: {}", first.borrow());
    // --8<-- [end:mutation]

    // --8<-- [start:guards]
    let reading = first.borrow();
    println!("write blocked: {}", second.try_borrow_mut().is_err());
    drop(reading);
    if let Ok(mut writing) = second.try_borrow_mut() {
        *writing += 1;
    }
    println!("after retry: {}", first.borrow());
    // --8<-- [end:guards]

    drop(second);
    println!("owners after drop: {}", Rc::strong_count(&first));
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shared_owners_see_the_same_value() {
        let first = Rc::new(RefCell::new(2));
        let second = Rc::clone(&first);
        assert!(Rc::ptr_eq(&first, &second));
        *second.borrow_mut() += 3;
        assert_eq!(*first.borrow(), 5);
        drop(first);
        assert_eq!(Rc::strong_count(&second), 1);
    }

    #[test]
    fn write_can_be_retried_after_read_guard_ends() {
        let cell = RefCell::new(2);
        let first = cell.borrow();
        let second = cell.borrow();
        assert!(cell.try_borrow_mut().is_err());
        drop(first);
        assert!(cell.try_borrow_mut().is_err());
        drop(second);
        let mut writer = cell.try_borrow_mut().expect("all readers released");
        *writer += 1;
        assert!(cell.try_borrow().is_err());
        assert!(cell.try_borrow_mut().is_err());
        drop(writer);
        assert_eq!(*cell.borrow(), 3);
    }
}
