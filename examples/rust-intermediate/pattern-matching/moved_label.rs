struct Job {
    label: String,
}

enum Event {
    Queued(Job),
    Idle,
}

fn main() {
    let events = [
        Event::Queued(Job {
            label: String::from("backup"),
        }),
        Event::Idle,
    ];

    for event in events {
        let Event::Queued(Job { label }) = event else {
            continue;
        };
        println!("label: {label}");
        let original = &event;
        println!("still queued: {}", matches!(original, Event::Queued(_)));
    }
}
