struct Job {
    priority: u8,
}

enum Event {
    Queued(Job),
    Idle,
}

fn describe(event: &Event) -> &'static str {
    match event {
        Event::Queued(Job { priority }) if *priority >= 5 => "urgent",
        Event::Idle => "idle",
    }
}

fn main() {
    println!("{}", describe(&Event::Queued(Job { priority: 4 })));
    println!("{}", describe(&Event::Idle));
}
