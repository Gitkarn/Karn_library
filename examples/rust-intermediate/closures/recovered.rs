fn update_twice<F: FnMut() -> u32>(mut run: F) -> (u32, u32) {
    (run(), run())
}

fn main() {
    let mut minutes = 3;
    let update = || {
        minutes += 1;
        minutes
    };
    println!("updates: {:?}", update_twice(update));

    let label = String::from("scan");
    let take_label = move || label;
    let finished = take_label();
    println!("finished: {finished}, {finished}");
}
