struct Job {
    label: String,
    priority: u8,
}

enum Event {
    Queued(Job),
    Idle,
}

fn describe(event: &Event) -> &'static str {
    match event {
        Event::Queued(Job { priority, .. }) if *priority >= 5 => "urgent",
        Event::Queued(_) => "queued",
        Event::Idle => "idle",
    }
}

fn main() {
    let events = [
        Event::Queued(Job {
            label: String::from("index"),
            priority: 4,
        }),
        Event::Idle,
    ];

    for event in events {
        println!("{}", describe(&event));
        let Event::Queued(Job { label, .. }) = &event else {
            println!("no label");
            continue;
        };
        println!("label: {label}");
        println!("original: {}", describe(&event));
    }
}
