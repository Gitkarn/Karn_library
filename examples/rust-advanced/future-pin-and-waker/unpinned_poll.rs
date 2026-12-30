use std::pin::Pin;

async fn value() -> u32 {
    7
}

fn main() {
    let mut task = value();
    let _ = Pin::new(&mut task);
}
