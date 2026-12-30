struct Job {
    label: String,
    priority: u8,
}

enum Event {
    Queued(Job),
    Idle,
}

fn classify(event: &Event) -> &'static str {
    match event {
        Event::Queued(Job { priority, .. }) if *priority >= 5 => "urgent",
        Event::Queued(_) => "queued",
        _ => "idle",
    }
}

fn label(event: &Event) -> Option<&str> {
    let Event::Queued(Job { label, .. }) = event else {
        return None;
    };
    Some(label.as_str())
}

fn main() {
    let job = Event::Queued(Job {
        label: String::from("build"),
        priority: 4,
    });
    assert_eq!(classify(&job), "queued");
    assert_eq!(label(&job), Some("build"));
    assert_eq!(classify(&job), "queued");
    assert_eq!(label(&Event::Idle), None);
    assert_eq!(classify(&Event::Idle), "idle");
    println!("quiz=ok");
}
