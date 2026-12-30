// --8<-- [start:types]
struct Job {
    label: String,
    priority: u8,
}

enum Event {
    Queued(Job),
    Idle,
    Stopped,
}
// --8<-- [end:types]

// --8<-- [start:match]
fn describe(event: &Event) -> String {
    match event {
        Event::Queued(Job { label, priority }) if *priority >= 5 => {
            format!("urgent: {label}")
        }
        Event::Queued(Job { label, .. }) => format!("queued: {label}"),
        _ => String::from("no queued job"),
    }
}
// --8<-- [end:match]

// --8<-- [start:let_else]
fn print_label(event: &Event) {
    let Event::Queued(Job { label, .. }) = event else {
        println!("no label");
        return;
    };
    println!("label: {label}");
}
// --8<-- [end:let_else]

fn main() {
    let urgent = Event::Queued(Job {
        label: String::from("backup"),
        priority: 5,
    });
    let routine = Event::Queued(Job {
        label: String::from("index"),
        priority: 4,
    });
    for event in [&urgent, &routine, &Event::Idle, &Event::Stopped] {
        println!("{}", describe(event));
        print_label(event);
    }
    println!("original: {}", describe(&urgent));
}
