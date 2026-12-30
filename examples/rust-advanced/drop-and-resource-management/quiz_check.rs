use std::cell::Cell;

struct Count<'a>(&'a Cell<u32>);

impl Drop for Count<'_> {
    fn drop(&mut self) {
        self.0.set(self.0.get() + 1);
    }
}

fn fail(counter: &Cell<u32>) -> Result<(), &'static str> {
    let _guard = Count(counter);
    Err("failure")?;
    Ok(())
}

struct Record<'a>(&'a Cell<u32>, u32);

impl Drop for Record<'_> {
    fn drop(&mut self) {
        self.0.set(self.0.get() * 10 + self.1);
    }
}

struct Pair<'a> {
    _first: Record<'a>,
    _second: Record<'a>,
}

fn main() {
    let count = Cell::new(0);
    // Q1: moving a value does not destroy it.
    let original = Count(&count);
    let owner = original;
    assert_eq!(count.get(), 0);
    // Q2: drop consumes the owner exactly once.
    drop(owner);
    assert_eq!(count.get(), 1);
    // Q3: locals are dropped in reverse order, fields in declaration order.
    let digits = Cell::new(0);
    {
        let _local = Record(&digits, 3);
        let _pair = Pair {
            _first: Record(&digits, 1),
            _second: Record(&digits, 2),
        };
    }
    assert_eq!(digits.get(), 123);
    // Q4: a return through ? releases its guard.
    assert_eq!(fail(&count), Err("failure"));
    assert_eq!(count.get(), 2);
    // Q5: safe Rust can skip a destructor. This guard owns no external resource.
    std::mem::forget(Count(&count));
    assert_eq!(count.get(), 2);
    println!("drop quiz: ok");
}
