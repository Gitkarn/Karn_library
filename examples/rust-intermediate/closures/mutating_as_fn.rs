fn read_twice<F: Fn() -> u32>(run: F) -> (u32, u32) {
    (run(), run())
}

fn main() {
    let mut minutes = 3;
    let update = || {
        minutes += 1;
        minutes
    };
    println!("{:?}", read_twice(update));
}
