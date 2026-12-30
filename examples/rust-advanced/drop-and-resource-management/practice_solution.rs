struct Permit<'a> {
    busy: &'a mut bool,
}

// --8<-- [start:acquire]
fn acquire(busy: &mut bool) -> Result<Permit<'_>, &'static str> {
    if *busy {
        return Err("busy");
    }
    *busy = true;
    Ok(Permit { busy })
}
// --8<-- [end:acquire]

// --8<-- [start:release]
impl Drop for Permit<'_> {
    fn drop(&mut self) {
        *self.busy = false;
    }
}
// --8<-- [end:release]

fn process(busy: &mut bool, input: &str) -> Result<u32, &'static str> {
    let _permit = acquire(busy)?;
    let number = input.parse().map_err(|_| "invalid number")?;
    Ok(number)
}

fn main() {
    // --8<-- [start:retry]
    let mut busy = true;
    assert!(matches!(acquire(&mut busy), Err("busy")));
    assert!(busy);
    busy = false;
    assert_eq!(process(&mut busy, "bad"), Err("invalid number"));
    assert!(!busy);
    assert_eq!(process(&mut busy, "42"), Ok(42));
    assert!(!busy);
    println!("permit reusable");
    // --8<-- [end:retry]
}
