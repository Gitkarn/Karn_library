struct Reading {
    sensor: String,
    value: i32,
}

enum Event {
    Reading(Reading),
    Offline,
}

// --8<-- [start:describe]
fn describe(event: &Event) -> String {
    match event {
        Event::Reading(Reading { sensor, value }) if *value >= 20 => {
            format!("high: {sensor}={value}")
        }
        Event::Reading(Reading { sensor, value }) => format!("normal: {sensor}={value}"),
        _ => String::from("offline"),
    }
}
// --8<-- [end:describe]

fn main() {
    let events = [
        Event::Reading(Reading {
            sensor: String::from("north"),
            value: 20,
        }),
        Event::Reading(Reading {
            sensor: String::from("south"),
            value: 19,
        }),
        Event::Offline,
    ];

    for event in &events {
        println!("{}", describe(event));
    }

    // --8<-- [start:labels]
    for event in &events {
        let Event::Reading(Reading { sensor, .. }) = event else {
            continue;
        };
        println!("sensor: {sensor}");
    }
    println!("original: {}", describe(&events[0]));
    // --8<-- [end:labels]
}
